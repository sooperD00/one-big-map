"""The base model and field types every contract model shares.

This file turns conventions into a types, so a field can't break a rule by accident.

These carry the interface spec's Conventions: absent values are null and never "",
datetimes are UTC in whole seconds ending in Z, and `name@version` strings share one
pattern.

Fields are "columns." A field is name + type + nullability + default + rules.
fields.py is like SQL's CREATE DOMAIN: a library of reusable column types with
the rules built in.
"""

from datetime import UTC, datetime
from typing import Annotated, get_args, get_origin

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    PlainSerializer,
    StringConstraints,
)
from pydantic.fields import FieldInfo

from onebigmap.contract.enums import Unit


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


# Blank (empty or whitespace only) is absent, and absent is null. `\S` needs one
# non-whitespace character anywhere, so " a " passes unchanged.
NonEmptyStr = Annotated[str, StringConstraints(pattern=r"\S")]

# The interface spec's `name@version` grammar (Conventions). Not semver: `owner-norm@1`
# and `maricopa@1` are versions too.
# Not `\d`. Be explicit with `[0-9]` because Python and Rust regex
# match any Unicode digit, including Arabic-Indic and Devanagari digits.
# `^…$` anchors are required: Pydantic regex searches anywhere in a string. With
# Python's `re`, use `fullmatch`, because there `$` also matches before a trailing
# newline.
_NAME = r"[a-z0-9]+(?:[-_][a-z0-9]+)*"
_VERSION = r"[A-Za-z0-9]+(?:[.+-][A-Za-z0-9]+)*"

NAME_PATTERN = rf"^{_NAME}$"
"""The name half alone: region ids, projection names and layer keys."""

VERSION_PATTERN = rf"^{_VERSION}$"
"""The version half alone: a layer's `version`."""

NAME_AT_VERSION_PATTERN = rf"^{_NAME}@{_VERSION}$"
"""The whole grammar, as the spec writes it."""

NameAtVersion = Annotated[str, StringConstraints(pattern=NAME_AT_VERSION_PATTERN)]

LayerKey = Annotated[str, StringConstraints(pattern=NAME_PATTERN)]
"""A layer registry key, such as `owner_portfolio`: the grammar's name half."""

Version = Annotated[str, StringConstraints(pattern=VERSION_PATTERN)]
"""A layer's `version`, such as `1`: the grammar's version half."""

CountyFips = Annotated[str, StringConstraints(pattern=r"^[0-9]{5}$")]

ApnNormalized = Annotated[str, StringConstraints(pattern=r"^[A-Z0-9]+$")]

FileDigest = Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{12}$")]
"""The first 12 hex characters of SHA-256 over a threshold or region file's bytes.
(See docs/field-guide.md#dossiers-worst-verdict-counts-digests.)"""

# A spec "number" greater than 0: an int stays an int and a float stays a float. The
# bound sits on each member, so the JSON Schema says `exclusiveMinimum` for both. On
# the union it would say `gt`, which JSON Schema doesn't know.
PositiveNumber = Annotated[int, Field(gt=0)] | Annotated[float, Field(gt=0)]


def is_numeric(value: object) -> bool:
    """True for an int or float. A bool is not numeric, though Python's bool is an int."""
    return isinstance(value, int | float) and not isinstance(value, bool)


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


def unit_of(target: FieldInfo | object) -> Unit | None:
    """The one `Unit` declared on a model field or a bare `Annotated` type, or None.

    Pass a field (`Parcel.model_fields["computed_acres"]`) or a type
    (`Annotated[float, Field(gt=0), Unit.ACRES]`). The unit is found by type, not by
    position, because constraints such as `Gt(gt=0)` share the metadata in whatever
    order they were declared. A type written `Annotated[float, Unit.X] | None` is a
    union, not an `Annotated`, so its unit is hidden and this returns None: write
    `Annotated[float | None, Unit.X]`. Two units on one field raise ValueError.
    """
    if isinstance(target, FieldInfo):
        metadata = target.metadata
    elif get_origin(target) is Annotated:
        metadata = get_args(target)[1:]
    else:
        metadata = []
    units = [item for item in metadata if isinstance(item, Unit)]
    if len(units) > 1:
        raise ValueError(f"more than one unit declared: {units}")
    return units[0] if units else None
