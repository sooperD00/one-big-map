"""The base model and field types every contract model shares.

This file is turns conventions into a types, so a field can't break a rule by accident.

These carry the interface spec's Conventions: absent values are null and never "",
datetimes are UTC in whole seconds ending in Z, and `name@version` strings share one
pattern.
"""

from datetime import UTC, datetime
from typing import Annotated

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    PlainSerializer,
    StringConstraints,
)


class ContractModel(BaseModel):
    """Strict, closed and immutable.

    Strict mode keeps `true` a bool and `"2.3"` a string. Python callers pass real
    types (`Verdict.PASS`, `date`, tuples); JSON input parses strings as usual.
    """

    model_config = ConfigDict(
        strict=True,
        extra="forbid",
        frozen=True,
        allow_inf_nan=False,
        str_min_length=1,
    )


NonEmptyStr = Annotated[str, StringConstraints(min_length=1)]

# Not semver: `owner-norm@1` and `maricopa@1` are versions too.
# Not `\d`. Be explicit with `[0-9]` because Python and Rust regex 
# match any Unicode digit, including Arabic-Indic and Devanagari digits.
# `^…$` anchors are required: Pydantic regex searches anywhere in a string.
NameAtVersion = Annotated[
    str, StringConstraints(pattern=r"^[a-z0-9][a-z0-9-]*@[A-Za-z0-9.\-]+$")
]

CountyFips = Annotated[str, StringConstraints(pattern=r"^[0-9]{5}$")]

ApnNormalized = Annotated[str, StringConstraints(pattern=r"^[A-Z0-9]+$")]

# A spec "number": an int stays an int and a float stays a float.
Number = int | float


# Two deliberate policies: a non-UTC offset is rejected, because it signals a
# caller bug; sub-second precision is truncated, because the contract stores
# whole seconds and dropping it loses nothing a reader needs.
def _utc_whole_seconds(value: datetime) -> datetime:
    offset = value.utcoffset()
    if offset is None:
        raise ValueError("datetime must be UTC, not naive")
    if offset:
        raise ValueError(f"datetime must be UTC, got offset {value:%:z}")
    return value.replace(tzinfo=UTC, microsecond=0)


def _format_utc(value: datetime) -> str:
    return value.isoformat().replace("+00:00", "Z")


UtcDatetime = Annotated[
    datetime,
    Field(description="UTC, whole seconds, ending in Z (2026-09-30T19:04:11Z)"),
    AfterValidator(_utc_whole_seconds),
    PlainSerializer(_format_utc, return_type=str, when_used="json"),
]


def utc_now() -> datetime:
    """The current time as the contract stores it: aware UTC, whole seconds."""
    return datetime.now(UTC).replace(microsecond=0)
