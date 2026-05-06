from decimal import Decimal, ROUND_HALF_UP

from django.conf import settings


def format_price(value):
    if value is None:
        return Decimal("0.00")
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def get_currency_symbol():
    symbol = settings.CURRENCY_SYMBOLS.get(
        settings.DEFAULT_CURRENCY, "$"
    )
    return symbol


def display_price(value):
    symbol = get_currency_symbol()
    return f"{symbol}{format_price(value)}"
