import random
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime


def wait_before_retry(attempt: int, retry_after=None):

    base_delay = 2
    max_delay = 30

    exponential_delay = min(
        max_delay,
        base_delay * (2 ** attempt)
    )

    jitter_delay = random.uniform(0, exponential_delay)

    if retry_after:
        try:
            # Retry-After can be seconds or an HTTP date
            try:
                server_delay = float(retry_after)
            except ValueError:
                retry_date = parsedate_to_datetime(retry_after)
                server_delay = (
                    retry_date - datetime.now(timezone.utc)
                ).total_seconds()

            delay = max(jitter_delay, server_delay, 0)

        except (ValueError, TypeError, OverflowError):
            delay = jitter_delay
    else:
        delay = jitter_delay

    print(f"Waiting {delay:.2f} seconds before retry...")
    time.sleep(delay)