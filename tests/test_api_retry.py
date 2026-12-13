from unittest.mock import patch, Mock
import requests

from src.ingestion.market_data import fetch_daily_data


def test_retry_after_timeout():

    successful_response = Mock()

    successful_response.json.return_value = {
        "Time Series (Daily)": {
            "2026-11-11": {
                "1. open": "100.00",
                "2. high": "105.00",
                "3. low": "98.00",
                "4. close": "103.00",
                "5. volume": "100000"
            }
        }
    }

    with patch(
        "src.ingestion.market_data.requests.get",
        side_effect=[
            requests.exceptions.Timeout("Connection timed out"),
            successful_response
        ]
    ) as mock_request:

        with patch(
            "src.ingestion.market_data.wait_before_retry"
        ) as mock_wait:

            df = fetch_daily_data("IBM")

            assert len(df) == 1
            assert df.iloc[0]["close"] == 103.00

            assert mock_request.call_count == 2
            mock_wait.assert_called_once()

    print("Retry test passed!")