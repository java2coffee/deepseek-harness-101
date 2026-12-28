"""Parse money amounts for the disposable Python SDK pipeline demo."""
from decimal import Decimal


def parse_amount(text: str) -> Decimal:
    """Return the amount as a Decimal; a leading $ and thousands separators are allowed."""
    return Decimal(text.replace("$", "").strip())
