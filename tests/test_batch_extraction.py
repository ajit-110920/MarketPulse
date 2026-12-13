from unittest.mock import patch

from src.ingestion.test_api import main
from src.ingestion.api_errors import DailyQuotaExceededError


def test_batch_stops_on_daily_quota():

    with patch(
        "src.ingestion.test_api.fetch_daily_data",
        side_effect=DailyQuotaExceededError(
            "Daily API quota exhausted."
        )
    ) as mock_fetch:

        main()

    mock_fetch.assert_called_once_with("IBM")