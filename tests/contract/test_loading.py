"""The two rules in onebigmap.contract's docstring: how to load, shown on a Parcel and
an answer, and where to import from.

Both rules belong to the whole package, not to one model. So their tests sit in this
file, apart from the model tests.
"""

import ast
import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from onebigmap import contract
from onebigmap.contract import LayerAnswer, Parcel

REPO = Path(__file__).parents[2]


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
    # The public list. A name joins or leaves it only on purpose, with an edit here too.
    public = {
        "Aggregate", "ContractModel", "Dossier", "LayerAnswer", "MailAddress",
        "MultiPolygon", "NAME_PATTERN", "Parcel", "ParcelId", "Polygon",
        "PositionalErrorBasis", "RANKED_VERDICTS", "Statistic", "Unit",
        "VERSION_PATTERN", "Verdict", "count_verdicts", "format_number", "unit_of",
        "utc_now", "worst_of",
    }
    assert len(contract.__all__) == len(set(contract.__all__))
    assert set(contract.__all__) == public
    assert [name for name in contract.__all__ if not hasattr(contract, name)] == []


def test_code_outside_the_contract_imports_from_its_root():
    # The contract's own modules, and their tests, import by module. Everything else
    # under src and tests comes through the package root, and takes only names in
    # __all__. The walk can't see a name reached through the package object, as in
    # `from onebigmap import contract` and then `contract.fields`.
    files = [
        path
        for folder in ("src", "tests")
        for path in sorted((REPO / folder).rglob("*.py"))
        if "contract" not in path.relative_to(REPO).parts[:-1]
    ]
    assert files
    through_a_submodule = []
    not_in_all = []
    for path in files:
        where = path.relative_to(REPO)
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                modules = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                modules = [node.module or ""]
            else:
                continue
            if any(module.startswith("onebigmap.contract.") for module in modules):
                through_a_submodule.append(f"{where}:{node.lineno}")
            if isinstance(node, ast.ImportFrom) and node.module == "onebigmap.contract":
                not_in_all += [
                    f"{where}:{node.lineno} {alias.name}"
                    for alias in node.names
                    if alias.name not in contract.__all__
                ]
    assert through_a_submodule == []
    assert not_in_all == []
