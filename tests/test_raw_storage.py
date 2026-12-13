import json
from unittest.mock import patch
from unittest.mock import MagicMock
from src.ingestion.market_data import fetch_daily_data

from src.ingestion.save_raw_data import save_raw_json


def test_save_raw_json(tmp_path):

    sample_data = {
        "Meta Data": {
            "2. Symbol": "IBM"
        },
        "Time Series (Daily)": {
            "2026-12-10": {
                "1. open": "286.09",
                "4. close": "278.38"
            }
        }
    }

    with patch(
        "src.ingestion.save_raw_data.RAW_DATA_DIR",
        tmp_path
    ):
        file_path = save_raw_json(sample_data, "IBM")

    assert file_path.exists()
    assert file_path.suffix == ".json"

    with open(file_path, "r", encoding="utf-8") as file:
        saved_data = json.load(file)

    assert saved_data == sample_data

def test_extraction_saves_raw_json(tmp_path):

    sample_data = {
        "Meta Data": {
            "2. Symbol": "IBM"
        },
        "Time Series (Daily)": {
            "2026-12-10": {
                "1. open": "286.09",
                "2. high": "289.74",
                "3. low": "273.38",
                "4. close": "278.38",
                "5. volume": "8941406"
            }
        }
    }

    mock_response = MagicMock()
    mock_response.json.return_value = sample_data

    with patch(
        "src.ingestion.market_data.requests.get",
        return_value=mock_response
    ), patch(
        "src.ingestion.save_raw_data.RAW_DATA_DIR",
        tmp_path
    ), patch(
        "src.ingestion.market_data.wait_for_rate_limit"
    ):
        df = fetch_daily_data("IBM")

    assert len(df) == 1
    assert df.iloc[0]["close"] == 278.38

    json_files = list(tmp_path.glob("IBM_*.json"))

    assert len(json_files) == 1

    with open(json_files[0], encoding="utf-8") as file:
        assert json.load(file) == sample_data    