"""Number formats for rule text and CSV cells (interface spec, Number formats).

JSON carries full precision; only text renders through here.
"""

import math
from decimal import ROUND_HALF_UP, Decimal

from onebigmap.contract.enums import Unit

KV = "kV"
"""A format-only unit: `line_voltage_kv` and the `min_voltage_kv` rule text."""

_DECIMALS: dict[str, int] = {
    Unit.FRACTION: 3,
    Unit.PERCENT: 1,
    Unit.METERS: 1,
    Unit.ACRES: 1,
    Unit.USD: 0,
    Unit.USD_PER_ACRE: 0,
    Unit.COUNT: 0,
    KV: 0,
}


def format_number(value: int | float, unit: str) -> str:
    """Render `value` in `unit`'s format.

    Rounds half away from zero on the value's shortest decimal form (its `repr`),
    which Python's `format()` does not, prints no thousands separators, and never
    prints a minus sign on zero.
    """
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise TypeError(f"not a number: {value!r}")
    if not math.isfinite(value):
        raise ValueError(f"not a finite number: {value!r}")
    try:
        places = _DECIMALS[unit]
    except KeyError:
        raise ValueError(f"no number format for unit {unit!r}") from None
    if isinstance(value, float):
        value = float(value)  # np.float64 subclasses float, but its NumPy 2 repr isn't a number
    rounded = Decimal(repr(value)).quantize(
        Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP
    )
    if rounded.is_zero():
        rounded = rounded.copy_abs()
    return f"{rounded:f}"
