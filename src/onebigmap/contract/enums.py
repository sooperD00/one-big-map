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
    """Interface spec, LayerAnswer record, Units."""

    PERCENT = "percent"
    FRACTION = "fraction"
    METERS = "m"
    ACRES = "acres"
    USD = "usd"
    USD_PER_ACRE = "usd_per_acre"
    COUNT = "count"


class Statistic(StrEnum):
    """Interface spec, LayerAnswer record, the `statistic` field."""

    MEAN = "mean"
    MEDIAN = "median"
    MIN = "min"
    MAX = "max"
    SUM = "sum"
    FRACTION = "fraction"
    COUNT = "count"
    CATEGORICAL = "categorical"
    BOOLEAN = "boolean"


class PositionalErrorBasis(StrEnum):
    """Interface spec, LayerAnswer record, Positional error basis."""

    PUBLISHED = "published"
    MAP_SCALE = "map_scale"
    ASSUMED = "assumed"
