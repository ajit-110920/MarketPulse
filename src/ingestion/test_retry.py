from unittest.mock import patch, Mock
import requests

from src.ingestion.market_data import fetch_daily_data


def test_retry_after_connection_failure():

    successful_response = Mock()

    successful_response.json.return_value = {
        "Time Series (Daily)": {
            "2026-11-11": {
                "1. open": "244.72",
                "2. high": "249.31",
                "3. low": "242.88",
                "4. close": "248.22",
                "5. volume": "3419582"
            }
        }
    }

    with patch(
        "src.ingestion.market_data.requests.get",
        side_effect=[
            requests.exceptions.ConnectionError("Network unavailable"),
            successful_response
        ]
    ) as mock_request:

        with patch(
            "src.ingestion.market_data.wait_before_retry"
        ) as mock_wait:

            df = fetch_daily_data("IBM")

            assert len(df) == 1
            assert df.iloc[0]["close"] == 248.22

            assert mock_request.call_count == 2
            mock_wait.assert_called_once()

    print("Retry test passed!")
    print("First request failed.")
    print("Second request succeeded.")
    print("Retry mechanism working correctly.")

def test_maximum_retries():

    with patch(
        "src.ingestion.market_data.requests.get",
        side_effect=requests.exceptions.ConnectionError("Network unavailable")
    ) as mock_request:

        with patch(
            "src.ingestion.market_data.wait_before_retry"
        ):

            try:
                fetch_daily_data("IBM")
                assert False, "Expected connection error"

            except requests.exceptions.ConnectionError:
                assert mock_request.call_count == 4

    print("Maximum retry test passed!")
    print("Initial attempt + 3 retries = 4 attempts.")

def test_retry_after_header():

    with patch(
        "src.ingestion.retry.time.sleep"
    ) as mock_sleep:

        from src.ingestion.retry import wait_before_retry

        wait_before_retry(0, retry_after="10")

        actual_delay = mock_sleep.call_args.args[0]

        assert actual_delay >= 10

    print("Retry-After test passed!")
    print("Server requested at least 10 seconds.")

def test_http_429_retry_after():
    error_response = Mock()
    error_response.status_code = 429
    error_response.headers = {"Retry-After": "10"}

    http_error = requests.exceptions.HTTPError(
        response=error_response
    )

    with patch(
        "src.ingestion.market_data.requests.get",
        side_effect=[
            http_error,
            Mock(
                json=Mock(return_value={
                    "Time Series (Daily)": {
                        "2026-11-11": {
                            "1. open": "244.72",
                            "2. high": "249.31",
                            "3. low": "242.88",
                            "4. close": "248.22",
                            "5. volume": "3419582"
                        }
                    }
                })
            )
        ]
    ):
        with patch(
            "src.ingestion.market_data.wait_before_retry"
        ) as mock_wait:
            df = fetch_daily_data("IBM")

            assert len(df) == 1
            mock_wait.assert_called_once_with(
                0,
                retry_after="10"
            )

    print("HTTP 429 retry test passed!")
    print("Retry-After header was correctly forwarded.")    

if __name__ == "__main__":
    test_retry_after_header()
    test_retry_after_connection_failure()
    test_maximum_retries()
    test_http_429_retry_after()