from datetime import UTC, datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from onebigmap.contract.fields import (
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


@pytest.mark.parametrize(
    "name", ["owner-norm@1", "maricopa@1", "solar-utility-scale@0.4.0"]
)
def test_name_at_version_accepts_the_specs_examples(name):
    assert Named(name=name).name == name


@pytest.mark.parametrize(
    "name",
    [
        "Maricopa@1",  # uppercase name
        "maricopa",  # no version
        "maricopa@",  # empty version
        "@1",  # empty name
        "-maricopa@1",  # name starts with a hyphen
        "maricopa@1@2",  # two @
        "maricopa@1 ",  # whitespace
        "",
    ],
)
def test_name_at_version_rejects(name):
    with pytest.raises(ValidationError):
        Named(name=name)


def test_empty_string_is_rejected():
    with pytest.raises(ValidationError):
        Text(text="")


def test_a_plain_str_field_rejects_an_empty_string():
    with pytest.raises(ValidationError):
        PlainText(text="")
    assert PlainText(text="x").text == "x"


def test_the_datetime_rules_appear_in_the_json_schema():
    schema = Stamp.model_json_schema()["properties"]["at"]
    assert schema["format"] == "date-time"
    assert schema["description"] == "UTC, whole seconds, ending in Z (2026-09-30T19:04:11Z)"
