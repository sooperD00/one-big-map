"""Number formats for rule text and CSV cells (interface spec, Number formats).

JSON carries full precision; only text renders through here.
"""

import math
from decimal import ROUND_HALF_UP, Decimal

from onebigmap.contract.enums import Unit
from onebigmap.contract.fields import is_numeric

_DECIMALS: dict[str, int] = {
    Unit.FRACTION: 3,
    Unit.PERCENT: 1,
    Unit.METERS: 1,
    Unit.ACRES: 1,
    Unit.USD_PER_ACRE: 0,
}


def format_number(value: int | float, unit: str, *, decimals: int | None = None) -> str:
    """Render `value` in `unit`'s format, or with `decimals` places when given.

    Rounds half away from zero on the value's shortest decimal form (its `repr`),
    which Python's `format()` does not, prints no thousands separators, and never
    prints a minus sign on zero. `decimals` is for rule text that has to widen at a
    false tie; CSV cells keep the unit's format.
    """
    if not is_numeric(value):
        raise TypeError(f"not a number: {value!r}")
    if not math.isfinite(value):
        raise ValueError(f"not a finite number: {value!r}")
    try:
        places = _DECIMALS[unit]
    except KeyError:
        raise ValueError(f"no number format for unit {unit!r}") from None
    if decimals is not None:
        if isinstance(decimals, bool) or not isinstance(decimals, int) or decimals < 0:
            raise ValueError(f"decimals must be a whole number of places: {decimals!r}")
        places = decimals
    if isinstance(value, float):
        value = float(value)  # np.float64 subclasses float, but its NumPy 2 repr isn't a number
    rounded = Decimal(repr(value)).quantize(
        Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP
    )
    if rounded.is_zero():
        rounded = rounded.copy_abs()
    return f"{rounded:f}"
