import os
import requests
import pandas as pd
from dotenv import load_dotenv
from src.ingestion.retry import wait_before_retry
from src.ingestion.rate_limiter import wait_for_rate_limit
from src.ingestion.save_raw_data import save_raw_json
from src.ingestion.api_errors import (
    DailyQuotaExceededError,
    APIRateLimitError,
    APIResponseError,
    classify_api_error
)
from src.validation.extraction_validator import validate_extracted_data
load_dotenv()

API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY")
BASE_URL = "https://www.alphavantage.co/query"

MAX_RETRIES = 3


def fetch_daily_data(symbol: str) -> pd.DataFrame:

    params = {
        "function": "TIME_SERIES_DAILY",
        "symbol": symbol,
        "outputsize": "compact",
        "apikey": API_KEY
    }

    for attempt in range(MAX_RETRIES + 1):

        try:
            wait_for_rate_limit()
            response = requests.get(
                BASE_URL,
                params=params,
                timeout=30
            )

            response.raise_for_status()
            data = response.json()

            # Handle Alpha Vantage API errors
            if "Information" in data or "Note" in data:

                message = data.get("Information") or data.get("Note")
                error_type = classify_api_error(str(message))

                if error_type == "daily_quota":
                    raise DailyQuotaExceededError(
                        "Daily API quota exhausted."
                    )

                if error_type == "rate_limit":

                    if attempt < MAX_RETRIES:
                        print(f"Rate limit reached for {symbol}.")
                        wait_before_retry(attempt)
                        continue

                    raise APIRateLimitError(
                        f"Rate limit retries exhausted for {symbol}."
                    )

                raise APIResponseError(
                    f"Permanent or unknown API error for {symbol}."
                )

                raise RuntimeError(f"API rate limit: {data}")

            if "Error Message" in data:
                raise ValueError(f"Invalid API request: {data}")

            if "Time Series (Daily)" not in data:
                raise ValueError(f"Unexpected API response: {data}")

            save_raw_json(data, symbol)

            daily_data = data["Time Series (Daily)"]
            df = pd.DataFrame.from_dict(
                daily_data,
                orient="index"
            )

            df.index.name = "date"
            df = df.reset_index()

            df.columns = [
                "date", "open", "high",
                "low", "close", "volume"
            ]

            df["date"] = pd.to_datetime(df["date"])

            price_columns = ["open", "high", "low", "close"]
            df[price_columns] = df[price_columns].astype(float)
            df["volume"] = df["volume"].astype("int64")
            validate_extracted_data(df)

            return df

        except requests.exceptions.HTTPError as error:
            status = error.response.status_code

            if status != 429 and not (500 <= status <= 599):
                raise

            if attempt == MAX_RETRIES:
                raise

            retry_after = error.response.headers.get("Retry-After")

            print(f"Temporary HTTP error: {status}")

            wait_before_retry(
                attempt,
                retry_after=retry_after
            )

        except (
            requests.exceptions.Timeout,
            requests.exceptions.ConnectionError
        ) as error:

            if attempt == MAX_RETRIES:
                raise

            print(f"Network error: {type(error).__name__}")
            wait_before_retry(attempt)

    raise RuntimeError(f"Failed to fetch data for {symbol}")