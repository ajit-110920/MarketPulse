import pytest

from src.ingestion.api_errors import classify_api_error
from unittest.mock import patch, MagicMock
from src.ingestion.market_data import fetch_daily_data
from src.ingestion.api_errors import DailyQuotaExceededError
from src.ingestion.api_errors import APIRateLimitError

@pytest.mark.parametrize("message, expected", [
    (
        "API rate limit is 1 request per second. "
        "Free plan supports 25 requests per day.",
        "rate_limit"
    ),
    (
        "Daily quota exceeded.",
        "daily_quota"
    ),
    (
        "Invalid API key.",
        "permanent_error"
    ),
    (
        "This is a premium endpoint.",
        "permanent_error"
    ),
    (
        "Unexpected server message.",
        "unknown_error"
    )
])
def test_classify_api_error(message, expected):

    assert classify_api_error(message) == expected

def test_daily_quota_no_retry():

    mock_response = MagicMock()

    mock_response.json.return_value = {
        "Information": "Daily quota exceeded."
    }

    with patch(
        "src.ingestion.market_data.requests.get",
        return_value=mock_response
    ) as mock_get, patch(
        "src.ingestion.market_data.wait_before_retry"
    ) as mock_retry, patch(
        "src.ingestion.market_data.wait_for_rate_limit"
    ):

        with pytest.raises(DailyQuotaExceededError):
            fetch_daily_data("IBM")

    mock_get.assert_called_once()
    mock_retry.assert_not_called()

def test_temporary_rate_limit_retry(tmp_path):

    rate_limit_response = MagicMock()
    rate_limit_response.json.return_value = {
        "Information": "API limit is 1 request per second."
    }

    success_response = MagicMock()
    success_response.json.return_value = {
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

    with patch(
        "src.ingestion.market_data.requests.get",
        side_effect=[rate_limit_response, success_response]
    ) as mock_get, patch(
        "src.ingestion.market_data.wait_before_retry"
    ) as mock_retry, patch(
        "src.ingestion.market_data.wait_for_rate_limit"
    ), patch(
        "src.ingestion.save_raw_data.RAW_DATA_DIR",
        tmp_path
    ):

        df = fetch_daily_data("IBM")

    assert mock_get.call_count == 2
    mock_retry.assert_called_once_with(0)
    assert len(df) == 1

def test_rate_limit_retries_exhausted():

    mock_response = MagicMock()

    mock_response.json.return_value = {
        "Information": "API limit is 1 request per second."
    }

    with patch(
        "src.ingestion.market_data.requests.get",
        return_value=mock_response
    ) as mock_get, patch(
        "src.ingestion.market_data.wait_before_retry"
    ) as mock_retry, patch(
        "src.ingestion.market_data.wait_for_rate_limit"
    ):

        with pytest.raises(APIRateLimitError):
            fetch_daily_data("IBM")

    assert mock_get.call_count == 4
    assert mock_retry.call_count == 3