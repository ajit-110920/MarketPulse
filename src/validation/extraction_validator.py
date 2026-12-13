import pandas as pd


def validate_extracted_data(df: pd.DataFrame) -> None:

    required_columns = {
        "date", "open", "high",
        "low", "close", "volume"
    }

    if df.empty:
        raise ValueError("Extracted DataFrame is empty.")

    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )