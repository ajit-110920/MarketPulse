class DailyQuotaExceededError(RuntimeError):
    pass


class APIRateLimitError(RuntimeError):
    pass


class APIResponseError(RuntimeError):
    pass


def classify_api_error(message: str) -> str:

    message = message.lower()

    if any(text in message for text in (
        "premium endpoint",
        "invalid api key",
        "invalid apikey",
        "demo api key"
    )):
        return "permanent_error"

    if any(text in message for text in (
        "daily quota exceeded",
        "daily limit reached",
        "daily request limit exceeded"
    )):
        return "daily_quota"

    if any(text in message for text in (
        "request per second",
        "requests per second",
        "request per minute",
        "requests per minute",
        "call frequency"
    )):
        return "rate_limit"

    return "unknown_error"