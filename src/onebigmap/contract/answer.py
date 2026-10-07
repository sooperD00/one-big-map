"""The LayerAnswer record (interface spec, The LayerAnswer record and Verdicts)."""

import math
import re
from datetime import date
from typing import Self

from pydantic import JsonValue, field_validator, model_validator

from onebigmap.contract.enums import PositionalErrorBasis, Statistic, Unit, Verdict
from onebigmap.contract.fields import (
    ContractModel,
    LayerKey,
    NameAtVersion,
    NonEmptyStr,
    PositiveNumber,
    UtcDatetime,
    Version,
    is_numeric,
)
from onebigmap.contract.parcel import ParcelId

NO_VALUE_VERDICTS = frozenset(
    {Verdict.UNKNOWN, Verdict.UNAVAILABLE, Verdict.NOT_EVALUATED, Verdict.NOT_APPLICABLE}
)
"""Verdicts whose answer carries a null `value`."""

RULE_VERDICTS = frozenset({Verdict.PASS, Verdict.FLAG, Verdict.FAIL})
"""Verdicts a comparison decided. Their answer carries a `rule`."""

NO_RULE_VERDICTS = frozenset(
    {Verdict.INFO, Verdict.UNAVAILABLE, Verdict.NOT_EVALUATED, Verdict.NOT_APPLICABLE}
)
"""Verdicts no comparison decided. Their `rule` is null. `unknown` is in neither set:
its `rule` is present when a comparison decided it, and null when none ran."""

NUMERIC_STATISTICS = frozenset(
    {Statistic.MEAN, Statistic.MEDIAN, Statistic.MIN, Statistic.SUM, Statistic.FRACTION}
)
"""Statistics a number `value` may carry. A string `value` is `categorical`."""

# The text of the `method` field on an `unavailable` answer. The error class is the
# exception's class name alone: no module path and no message.
_REQUEST_FAILED = re.compile(r"request failed: [A-Za-z_][A-Za-z0-9_]*")


class LayerAnswer(ContractModel):
    """What every layer returns. Every key is present; absent values are null.

    Frozen stops assignment to a field, not edits inside `detail` or `caveats`, so a
    changed answer is a new record built with `model_validate` [t-06dd86].
    """

    layer: LayerKey
    layer_version: Version
    parcel_id: ParcelId
    question: NonEmptyStr
    value: int | float | NonEmptyStr | None
    units: Unit | None
    statistic: Statistic | None
    verdict: Verdict
    threshold_set: NameAtVersion | None
    rule: NonEmptyStr | None
    source: NonEmptyStr
    source_date: date | None
    fetched_at: UtcDatetime
    from_cache: bool
    stale: bool
    resolution_m: PositiveNumber | None
    # The constraint's error alone. ε is detail.epsilon_m. (See
    # docs/field-guide.md#layer-answers-verdicts-units-positional-error.)
    positional_error_m: PositiveNumber | None
    positional_error_basis: PositionalErrorBasis | None
    method: NonEmptyStr
    caveats: list[NonEmptyStr]
    # Free-form beyond each layer's documented keys, so not checked for "".
    detail: dict[str, JsonValue]

    @field_validator("detail")
    @classmethod
    def _detail_is_finite(cls, detail: dict[str, JsonValue]) -> dict[str, JsonValue]:
        # JsonValue rejects NaN from Python input but takes a NaN or Infinity token
        # from JSON input, which would then serialize as null. Neither is a JSON value.
        pending: list[JsonValue] = [detail]
        while pending:
            item = pending.pop()
            if isinstance(item, float) and not math.isfinite(item):
                raise ValueError("detail holds JSON values only: no NaN or infinity")
            if isinstance(item, dict):
                pending.extend(item.values())
            elif isinstance(item, list):
                pending.extend(item)
        return detail

    @model_validator(mode="after")
    def _rules(self) -> Self:
        if self.verdict in NO_VALUE_VERDICTS and self.value is not None:
            raise ValueError(f"a {self.verdict} answer has a null value")
        # Each layer declares one (statistic, units) pair; these are the rules that
        # hold for every layer.
        if self.value is None:
            if self.statistic is not None or self.units is not None:
                raise ValueError("a null value has a null statistic and null units")
        elif is_numeric(self.value):
            if self.statistic not in NUMERIC_STATISTICS:
                raise ValueError(
                    "a number value has a statistic of mean, median, min, sum or fraction"
                )
            if self.units is None:
                raise ValueError("a number value has units")
            # A value lies inside its unit's range (interface spec, Units).
            if self.value < 0:
                raise ValueError("a number value is not negative")
            if self.units is Unit.FRACTION and self.value > 1:
                raise ValueError("a fraction value is at most 1")
        else:
            if self.statistic is not Statistic.CATEGORICAL:
                raise ValueError("a string value has the statistic categorical")
            if self.units is not None:
                raise ValueError("a string value has null units")
        if (self.positional_error_basis is None) != (self.positional_error_m is None):
            raise ValueError(
                "positional_error_basis is null exactly when positional_error_m is null"
            )
        if self.stale and not self.from_cache:
            raise ValueError("a stale answer is served from the cache")
        if self.verdict is Verdict.UNAVAILABLE and self.from_cache:
            raise ValueError("an unavailable answer is never served from the cache")
        if self.verdict in RULE_VERDICTS and self.rule is None:
            raise ValueError("pass, flag and fail answers carry a rule")
        if self.verdict in NO_RULE_VERDICTS and self.rule is not None:
            raise ValueError(
                "info, unavailable, not_evaluated and not_applicable answers have a null rule"
            )
        if self.verdict is Verdict.UNAVAILABLE:
            if not _REQUEST_FAILED.fullmatch(self.method):
                raise ValueError(
                    "an unavailable answer's method is 'request failed: <error class>'"
                )
            if not self.caveats:
                raise ValueError("an unavailable answer has a caveat describing the failure")
        return self
