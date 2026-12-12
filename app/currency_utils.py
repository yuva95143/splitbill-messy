import math


def parse_amount(value):
    """Return a positive, finite float with at most 2 decimals, or raise ValueError."""
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise ValueError("amount")
    try:
        number = to_float(value)
    except ValueError:
        raise ValueError("amount") from None
    if not _is_valid_amount(number):
        raise ValueError("amount")
    return number


def _is_valid_amount(number):
    return math.isfinite(number) and number > 0 and round(number, 2) == number


def to_float(value):
    if isinstance(value, str):
        value = value.strip().replace("Rs", "").replace("₹", "")
    return float(value)
