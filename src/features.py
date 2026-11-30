import numpy as np
import pandas as pd

FLAGS = [
    "early_access", "free_to_play",
    "action", "adventure", "casual", "indie", "rpg", "simulation", "strategy", "sports", "racing", "mmo",
    "mac", "linux", "english", "website", "self_published",
    "single_player", "multi_player", "co_op", "pvp", "steam_cloud", "full_controller", "partial_controller",
    "leaderboards", "workshop", "in_app_purchases", "vr_only",
]


def build_features(df):
    """The model inputs, all things a studio sets before launch. Every column is a number or a 0/1 flag.

    Price goes in as bands with under 5 as the reference, since the EDA showed the rate going up and then down with price.
    The well-reviewed rate dips in 2014 and rises after it, so games from before 2014 get a flag next to the year.
    """
    X = pd.DataFrame(index=df.index)
    X["year"] = df["year"]
    X["before_2014"] = (df["year"] < 2014).astype(int)
    X["free"] = (df["price"] == 0).astype(int)
    X["price_5_to_10"] = df["price"].between(5, 9.99).astype(int)
    X["price_10_to_20"] = df["price"].between(10, 19.99).astype(int)
    X["price_20_to_40"] = df["price"].between(20, 39.99).astype(int)
    X["price_40_up"] = (df["price"] >= 40).astype(int)
    for col in FLAGS:
        X[col] = df[col].astype(int)
    X["mature"] = (df["required_age"] >= 17).astype(int)
    X["first_game"] = (df["developer_games_before"] == 0).astype(int)
    X["has_achievements"] = (df["achievements"] > 0).astype(int)
    X["log_languages"] = np.log1p(df["languages"])
    X["log_screenshots"] = np.log1p(df["screenshots"])
    X["log_about_words"] = np.log1p(df["about_words"])
    return X
