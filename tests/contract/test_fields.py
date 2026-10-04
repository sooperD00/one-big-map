import re
from datetime import UTC, datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from onebigmap.contract.fields import (
    NAME_AT_VERSION_PATTERN,
    NAME_PATTERN,
    ContractModel,
    NameAtVersion,
    NonEmptyStr,
    UtcDatetime,
    utc_now,
)


class Stamp(ContractModel):
    at: UtcDatetime


class Named(ContractModel):
    name: NameAtVersion


class Text(ContractModel):
    text: NonEmptyStr


class PlainText(ContractModel):
    text: str


def test_datetime_serializes_utc_ending_in_z():
    stamp = Stamp(at=datetime(2026, 9, 30, 19, 4, 11, tzinfo=UTC))
    assert stamp.model_dump_json() == '{"at":"2026-09-30T19:04:11Z"}'


def test_datetime_round_trips_through_json():
    text = '{"at":"2026-09-30T19:04:11Z"}'
    assert Stamp.model_validate_json(text).model_dump_json() == text


def test_datetime_truncates_fractional_seconds():
    stamp = Stamp.model_validate_json('{"at":"2026-09-30T19:04:11.987654Z"}')
    assert stamp.at == datetime(2026, 9, 30, 19, 4, 11, tzinfo=UTC)
    assert stamp.model_dump_json() == '{"at":"2026-09-30T19:04:11Z"}'


def test_datetime_accepts_a_zero_offset():
    stamp = Stamp.model_validate_json('{"at":"2026-09-30T19:04:11+00:00"}')
    assert stamp.model_dump_json() == '{"at":"2026-09-30T19:04:11Z"}'


def test_datetime_rejects_naive():
    with pytest.raises(ValidationError, match="naive"):
        Stamp(at=datetime(2026, 9, 30, 19, 4, 11))
    with pytest.raises(ValidationError, match="naive"):
        Stamp.model_validate_json('{"at":"2026-09-30T19:04:11"}')


def test_datetime_rejects_another_offset():
    phoenix = timezone(timedelta(hours=-7))
    with pytest.raises(ValidationError, match="got offset -07:00"):
        Stamp(at=datetime(2026, 9, 30, 12, 4, 11, tzinfo=phoenix))
    with pytest.raises(ValidationError, match="got offset -07:00"):
        Stamp.model_validate_json('{"at":"2026-09-30T12:04:11-07:00"}')


def test_utc_now_is_aware_utc_in_whole_seconds():
    now = utc_now()
    assert now.utcoffset() == timedelta(0)
    assert now.microsecond == 0
    assert Stamp(at=now).at == now


# name@version: the spec's grammar (Conventions), with its accept and reject lists.

SPEC_GRAMMAR = r"^[a-z0-9]+(?:[-_][a-z0-9]+)*@[A-Za-z0-9]+(?:[.+-][A-Za-z0-9]+)*$"


def test_the_pattern_is_the_specs_grammar():
    assert NAME_AT_VERSION_PATTERN == SPEC_GRAMMAR


@pytest.mark.parametrize(
    "name",
    [
        "solar-utility-scale@0.4.0",
        "owner-norm@1",
        "maricopa@1",
        "maricopa_bulk@1",  # underscores, as adapter and layer keys use them
        "x@1.0.0+ab12",  # + for build data, such as a snapshot hash
        "maricopa@2026-10-01",
    ],
)
def test_name_at_version_accepts(name):
    assert Named(name=name).name == name


@pytest.mark.parametrize(
    "name",
    [
        "maricopa@.",  # punctuation-only version
        "a--b@1",  # doubled hyphen
        "a-@1",  # trailing hyphen
        "-maricopa@1",  # leading hyphen
        "Maricopa@1",  # uppercase name
        "a@1.",  # version ends in punctuation
        "a@",  # empty version
        "maricopa",  # no version
        "@1",  # empty name
        "maricopa@1@2",  # two @
        "maricopa@1 ",  # whitespace
        "maricopa@1\n",  # Pydantic's Rust regex: $ doesn't match before a newline
        "",
    ],
)
def test_name_at_version_rejects(name):
    with pytest.raises(ValidationError):
        Named(name=name)


def test_the_pattern_with_pythons_re_needs_fullmatch():
    # Python's $ matches before a trailing newline; fullmatch doesn't.
    assert re.match(NAME_AT_VERSION_PATTERN, "maricopa@1\n")
    assert not re.fullmatch(NAME_AT_VERSION_PATTERN, "maricopa@1\n")


@pytest.mark.parametrize("name", ["owner_portfolio", "maricopa-az", "land-screening-v1"])
def test_the_name_half_accepts_keys_and_ids(name):
    assert re.fullmatch(NAME_PATTERN, name)


@pytest.mark.parametrize("name", ["owner_portfolio@1", "Maricopa", "a__b", ""])
def test_the_name_half_rejects(name):
    assert not re.fullmatch(NAME_PATTERN, name)


# NonEmptyStr: blank (empty or whitespace only) is rejected; anything else is kept as given


@pytest.mark.parametrize("blank", ["", " ", "   ", "\t\n", "\u00a0"])
def test_a_blank_string_is_rejected(blank):
    with pytest.raises(ValidationError):
        Text(text=blank)


@pytest.mark.parametrize("text", [" a ", "a", "  503-85-011"])
def test_a_string_with_content_is_kept_unchanged(text):
    assert Text(text=text).text == text


def test_a_plain_str_field_rejects_an_empty_string():
    with pytest.raises(ValidationError):
        PlainText(text="")
    assert PlainText(text="x").text == "x"


def test_the_datetime_rules_appear_in_the_json_schema():
    schema = Stamp.model_json_schema()["properties"]["at"]
    assert schema["format"] == "date-time"
    assert schema["description"] == "UTC, whole seconds, ending in Z (2026-09-30T19:04:11Z)"
