"""The loading rule in onebigmap.contract's docstring, shown on a Parcel and an answer."""

import json

import pytest
from pydantic import ValidationError

from onebigmap import contract
from onebigmap.contract import LayerAnswer, Parcel


def test_json_text_loads_with_model_validate_json(parcel_json, answer_json):
    assert Parcel.model_validate_json(json.dumps(parcel_json))
    assert LayerAnswer.model_validate_json(json.dumps(answer_json))


def test_parsed_json_fails_model_validate(parcel_json, answer_json):
    # The four kinds the docstring names, by error type: a date, a datetime and a tuple
    # on the Parcel, an enum and a datetime on the answer. Message text can't tell them
    # apart: "valid date" also matches "valid datetime".
    with pytest.raises(ValidationError) as caught:
        Parcel.model_validate(parcel_json)
    assert {error["type"] for error in caught.value.errors()} == {
        "date_type", "datetime_type", "tuple_type"
    }
    with pytest.raises(ValidationError) as caught:
        LayerAnswer.model_validate(answer_json)
    assert {error["type"] for error in caught.value.errors()} == {
        "is_instance_of", "datetime_type"
    }


def test_python_objects_load_with_model_validate(parcel_json):
    parcel = Parcel.model_validate_json(json.dumps(parcel_json))
    assert Parcel.model_validate(parcel.model_dump()) == parcel


def test_the_package_exports():
    for name in contract.__all__:
        assert getattr(contract, name)
