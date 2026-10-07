"""The contract's enumerations, as the interface spec names them."""

from enum import StrEnum


class Verdict(StrEnum):
    """Interface spec, Verdicts. Members are in the spec's order.

    Iterate with `list(Verdict)` for spec order. `sorted()`, `min()`, `max()` and `<`
    compare the string values alphabetically. For a worst-first ranking, use
    `RANKED_VERDICTS` in `dossier.py`.
    """

    PASS = "pass"
    FLAG = "flag"
    FAIL = "fail"
    INFO = "info"
    UNKNOWN = "unknown"
    UNAVAILABLE = "unavailable"
    NOT_EVALUATED = "not_evaluated"
    NOT_APPLICABLE = "not_applicable"


class Unit(StrEnum):
    """Interface spec, LayerAnswer record, Units.

    `percent` is a slope gradient, never a share. A share is a `fraction`. (See
    docs/field-guide.md#layer-answers-verdicts-units-positional-error.)
    """

    PERCENT = "percent"
    FRACTION = "fraction"
    METERS = "m"
    ACRES = "acres"
    USD_PER_ACRE = "usd_per_acre"


class Statistic(StrEnum):
    """Interface spec, LayerAnswer record, the `statistic` field."""

    MEAN = "mean"
    MEDIAN = "median"
    MIN = "min"
    SUM = "sum"
    FRACTION = "fraction"
    CATEGORICAL = "categorical"


class PositionalErrorBasis(StrEnum):
    """Interface spec, LayerAnswer record, Positional error basis.

    (See docs/field-guide.md#layer-answers-verdicts-units-positional-error.)
    """

    PUBLISHED = "published"
    MAP_SCALE = "map_scale"
    ASSUMED = "assumed"
