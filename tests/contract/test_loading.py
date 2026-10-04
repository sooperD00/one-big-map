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
    with pytest.raises(ValidationError, match="valid date"):
        Parcel.model_validate(parcel_json)
    with pytest.raises(ValidationError, match="instance of Verdict"):
        LayerAnswer.model_validate(answer_json)


def test_python_objects_load_with_model_validate(parcel_json):
    parcel = Parcel.model_validate_json(json.dumps(parcel_json))
    assert Parcel.model_validate(parcel.model_dump()) == parcel


def test_the_package_exports():
    for name in contract.__all__:
        assert getattr(contract, name)
