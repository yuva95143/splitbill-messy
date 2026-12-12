from decimal import Decimal, InvalidOperation

from app.exceptions import InvalidInput

MAX_AMOUNT = Decimal(10) ** 9


def parse_amount(value):
    """Return a positive Decimal of at most MAX_AMOUNT with at most 2 decimals, or raise InvalidInput."""
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise InvalidInput("amount")
    try:
        number = Decimal(str(value).strip())
    except InvalidOperation:
        raise InvalidInput("amount") from None
    if not _is_valid_amount(number):
        raise InvalidInput("amount")
    return number


def _is_valid_amount(number):
    return number.is_finite() and 0 < number <= MAX_AMOUNT and number.as_tuple().exponent >= -2
