from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CSV_PATH = DATA_DIR / "games.csv"
DATA_PATH = DATA_DIR / "games.parquet"

# the newest release date with more than one game; the few dates after it are planned releases
LAST_DATE = "2026-03-02"
MIN_REVIEWS = 50
WELL_REVIEWED = 0.8
LAST_TRAIN_YEAR = 2023
TEST_YEAR = 2024

GAME_GENRES = [
    "Action", "Adventure", "Casual", "RPG", "Simulation",
    "Strategy", "Sports", "Racing", "Massively Multiplayer",
]
SOFTWARE_GENRES = [
    "Utilities", "Design & Illustration", "Animation & Modeling", "Education", "Video Production",
    "Game Development", "Audio Production", "Software Training", "Photo Editing", "Web Publishing",
    "Accounting", "Movie", "Documentary", "360 Video", "Episodic", "Short", "Tutorial",
]

GENRE_FLAGS = {
    "Action": "action",
    "Adventure": "adventure",
    "Casual": "casual",
    "Indie": "indie",
    "RPG": "rpg",
    "Simulation": "simulation",
    "Strategy": "strategy",
    "Sports": "sports",
    "Racing": "racing",
    "Massively Multiplayer": "mmo",
    "Free To Play": "free_to_play",
    "Early Access": "early_access",
}

# Steam Trading Cards and Family Sharing are left out, see the leakage list in notes.md
CATEGORY_FLAGS = {
    "Single-player": "single_player",
    "Multi-player": "multi_player",
    "Co-op": "co_op",
    "PvP": "pvp",
    "Steam Cloud": "steam_cloud",
    "Full controller support": "full_controller",
    "Partial Controller Support": "partial_controller",
    "Steam Leaderboards": "leaderboards",
    "Steam Workshop": "workshop",
    "In-App Purchases": "in_app_purchases",
    "VR Only": "vr_only",
}


def build_parquet(csv_path=CSV_PATH, out_path=DATA_PATH):
    """Turn the downloaded games.csv into the parquet file the notebooks read.

    The CSV header has "DiscountDLC count" as one name, so every row has one more field than the header.
    The header is rebuilt with "Discount" and "DLC count" as two columns before the rows are read.
    """
    header = pd.read_csv(csv_path, nrows=0).columns.tolist()
    names = [c for c in header if c != "DiscountDLC count"]
    names[7:7] = ["Discount", "DLC count"]
    df = pd.read_csv(csv_path, names=names, header=0, index_col=False)
    df["Release date"] = pd.to_datetime(df["Release date"], format="mixed")
    df.to_parquet(out_path, index=False)


def has_any(lists, names):
    return lists.apply(lambda x: any(name in x for name in names))


def count_list(text):
    """Count the items in a list stored as text, such as "['English', 'French']"."""
    return (text.str.count(",") + 1).where(text != "[]", 0)


def load_games(path=DATA_PATH):
    """Load the released games with the columns a studio sets before launch, plus the review counts."""
    raw = pd.read_parquet(path)
    genres = raw["Genres"].fillna("").str.split(",")
    software = has_any(genres, SOFTWARE_GENRES) & ~has_any(genres, GAME_GENRES)
    playtest = raw["Name"].str.contains("playtest", case=False, na=False)
    keep = (raw["Release date"] <= LAST_DATE) & raw["Genres"].notna() & ~playtest & ~software
    raw = raw[keep].reset_index(drop=True)

    df = pd.DataFrame({
        "app_id": raw["AppID"],
        "name": raw["Name"],
        "release_date": raw["Release date"],
        "year": raw["Release date"].dt.year,
        "month": raw["Release date"].dt.month,
        "developers": raw["Developers"].fillna("Unknown"),
        "publishers": raw["Publishers"].fillna("Unknown"),
        "price": raw["Price"],
        "free": raw["Price"] == 0,
        "required_age": raw["Required age"],
        "mac": raw["Mac"],
        "linux": raw["Linux"],
        "languages": count_list(raw["Supported languages"]),
        "audio_languages": count_list(raw["Full audio languages"]),
        "english": raw["Supported languages"].str.contains("'English'", regex=False),
        "achievements": raw["Achievements"],
        "screenshots": raw["Screenshots"].str.count(",").add(1).fillna(0).astype(int),
        "about_words": raw["About the game"].str.split().str.len().fillna(0).astype(int),
        "website": raw["Website"].notna(),
    })

    dev_list = df["developers"].str.split(",")
    pub_list = df["publishers"].str.split(",")
    df["self_published"] = [bool(set(d) & set(p)) for d, p in zip(dev_list, pub_list)]
    # games by the same developer released on an earlier day, so a game's own release day is never counted
    first_day = df.groupby(["developers", "release_date"]).size().groupby(level=0).cumsum()
    games_up_to = first_day.groupby(level=0).shift(fill_value=0)
    df["developer_games_before"] = games_up_to.reindex(
        pd.MultiIndex.from_frame(df[["developers", "release_date"]])
    ).to_numpy()
    df.loc[df["developers"] == "Unknown", "developer_games_before"] = 0

    genre_lists = raw["Genres"].str.split(",")
    for genre, col in GENRE_FLAGS.items():
        df[col] = has_any(genre_lists, [genre])
    category_lists = raw["Categories"].fillna("").str.split(",")
    for category, col in CATEGORY_FLAGS.items():
        df[col] = has_any(category_lists, [category])

    # kept for the EDA only
    df["genres"] = raw["Genres"]
    df["categories"] = raw["Categories"]
    df["tags"] = raw["Tags"]

    df["positive"] = raw["Positive"]
    df["negative"] = raw["Negative"]
    df["reviews"] = df["positive"] + df["negative"]
    df["positive_share"] = (df["positive"] / df["reviews"]).where(df["reviews"] > 0)
    df["labelled"] = df["reviews"] >= MIN_REVIEWS
    df["well_reviewed"] = (df["positive_share"] >= WELL_REVIEWED).astype("Int8").where(df["labelled"])
    return df


def time_split(df):
    """Split the labelled games by release year: train up to 2023, test on 2024.

    Games from 2025 on are left out, since most of them had under a year to collect 50 reviews.
    """
    labelled = df[df["labelled"]]
    train = labelled[labelled["year"] <= LAST_TRAIN_YEAR]
    test = labelled[labelled["year"] == TEST_YEAR]
    return train, test
