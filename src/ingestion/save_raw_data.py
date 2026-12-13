import json
from pathlib import Path
from datetime import datetime, timezone
import pandas as pd

RAW_DATA_DIR = Path("data/raw")


def save_raw_data(df: pd.DataFrame, symbol: str):

    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    file_path = RAW_DATA_DIR / f"{symbol}_{timestamp}.csv"

    df.to_csv(file_path, index=False)

    print(f"Data saved: {file_path}")

    return file_path

def save_raw_json(data: dict, symbol: str) -> Path:

    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    file_path = RAW_DATA_DIR / f"{symbol}_{timestamp}.json"

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    print(f"Raw JSON saved: {file_path}")

    return file_path