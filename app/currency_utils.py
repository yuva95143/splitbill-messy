import math


def parse_amount(value):
    """Return a positive, finite float with at most 2 decimals, or raise ValueError."""
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise ValueError("amount")
    try:
        number = to_float(value)
    except ValueError:
        raise ValueError("amount") from None
    if not math.isfinite(number) or number <= 0 or round(number, 2) != number:
        raise ValueError("amount")
    return number


def to_float(value):
    if isinstance(value, str):
        value = value.strip().replace("Rs", "").replace("₹", "")
    return float(value)


def round_rupees(value):
    return round(to_float(value), 2)


def as_money(value):
    # Sometimes a string, sometimes a float. Callers guess.
    if isinstance(value, str):
        return f"{round_rupees(value):.2f}"
    return round(value, 2)
