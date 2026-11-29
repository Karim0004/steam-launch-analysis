from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CSV_PATH = DATA_DIR / "games.csv"
DATA_PATH = DATA_DIR / "games.parquet"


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
