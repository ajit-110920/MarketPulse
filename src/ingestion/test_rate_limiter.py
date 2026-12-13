from unittest.mock import patch
from src.ingestion import rate_limiter


def test_rate_limiter_waits():

    with patch.object(
        rate_limiter,
        "_last_request_time",
        100
    ):
        with patch(
            "src.ingestion.rate_limiter.time.monotonic",
            side_effect=[101, 102]
        ):
            with patch(
                "src.ingestion.rate_limiter.time.sleep"
            ) as mock_sleep:

                rate_limiter.wait_for_rate_limit()

                mock_sleep.assert_called_once_with(1)

    print("Rate limiter test passed!")
    print("Request spacing is working correctly.")


if __name__ == "__main__":
    test_rate_limiter_waits()