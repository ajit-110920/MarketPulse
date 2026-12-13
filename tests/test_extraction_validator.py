import pandas as pd
import pytest

from src.validation.extraction_validator import (
    validate_extracted_data
)


def test_valid_data():

    df = pd.DataFrame({
        "date": ["2026-12-10"],
        "open": [286.09],
        "high": [289.74],
        "low": [273.38],
        "close": [278.38],
        "volume": [8941406]
    })

    validate_extracted_data(df)


def test_empty_dataframe():

    df = pd.DataFrame()

    with pytest.raises(ValueError, match="empty"):
        validate_extracted_data(df)


def test_missing_columns():

    df = pd.DataFrame({
        "date": ["2026-12-10"],
        "close": [278.38]
    })

    with pytest.raises(ValueError, match="Missing required columns"):
        validate_extracted_data(df)