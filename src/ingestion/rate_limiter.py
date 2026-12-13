import time

REQUEST_INTERVAL = 2

_last_request_time = 0


def wait_for_rate_limit():
    global _last_request_time

    current_time = time.monotonic()

    elapsed = current_time - _last_request_time

    remaining = REQUEST_INTERVAL - elapsed

    if remaining > 0:
        print(f"Rate limiter: waiting {remaining:.2f} seconds...")
        time.sleep(remaining)

    _last_request_time = time.monotonic()