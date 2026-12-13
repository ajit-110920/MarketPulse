import pytest
from unittest.mock import patch


@pytest.fixture(autouse=True)
def isolate_raw_storage(tmp_path):

    with patch(
        "src.ingestion.save_raw_data.RAW_DATA_DIR",
        tmp_path
    ):
        yield