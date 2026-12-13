from src.ingestion.market_data import fetch_daily_data
from src.ingestion.save_raw_data import save_raw_data
from src.ingestion.api_errors import DailyQuotaExceededError

symbols = ["IBM", "MSFT", "AAPL"]


def main():
    for symbol in symbols:
        print(f"\nFetching {symbol}...")

        try:
            df = fetch_daily_data(symbol)

            print(df.head(3))
            print("Total records:", len(df))

            save_raw_data(df, symbol)

        except DailyQuotaExceededError:
            print("Daily API quota exhausted. Stopping extraction.")
            break

        except Exception as e:
            print(f"Failed to process {symbol}: {type(e).__name__}")
            continue


if __name__ == "__main__":
    main()