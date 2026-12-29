from decimal import ROUND_HALF_UP, Decimal


def from_zloty_to_grosze(amount: Decimal):
    return int((amount * 100).to_integral_value(rounding=ROUND_HALF_UP))


def from_grosze_to_zloty(amount: int):
    return (Decimal(amount) / 100).quantize(Decimal("0.01"))
