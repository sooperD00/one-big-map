"""The contract models against the field tables in docs/interface-spec.md.

Each test reads a table straight from the spec, so a field added, renamed or made
nullable on one side and not the other fails here. Names are compared for all five
tables. Nullability is compared too: a spec type that says "or null" must accept None.
The Parcel table's Required column must match which fields the model requires.

The last test reads the spec's LayerAnswer example instead of a table, and holds the
`answer_json` fixture to it.

If a table's layout changes (a renamed column, a new heading), these tests fail on the
parse, not on the models. Fix the parser to match the spec, never the other way round.
"""

import json
import re
from pathlib import Path
from types import NoneType
from typing import get_args

import pytest

from onebigmap.contract import Aggregate, Dossier, LayerAnswer, MailAddress, Parcel

SPEC = Path(__file__).parents[2] / "docs" / "interface-spec.md"


def spec_table(heading: str, first_column: str) -> dict[str, list[str]]:
    """The table under `heading` whose header starts `| <first_column> |`, as
    field name → its remaining cells."""
    text = SPEC.read_text()
    section = text[text.index(f"\n{heading}\n") :]
    lines = section[section.index(f"| {first_column} |") :].splitlines()
    rows = {}
    for line in lines[2:]:  # skip the header and the --- row
        if not line.startswith("|"):
            break
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        rows[re.fullmatch(r"`([^`]+)`", cells[0]).group(1)] = cells[1:]
    return rows


def spec_example(heading: str) -> dict:
    """The first `json` block under `heading`, parsed."""
    text = SPEC.read_text()
    section = text[text.index(f"\n{heading}\n") :]
    block = section[section.index("```json\n") + len("```json\n") :]
    return json.loads(block[: block.index("\n```")])


TABLES = [
    (Parcel, "## The Parcel object", "Field"),
    (MailAddress, "### MailAddress", "Field"),
    (LayerAnswer, "## The LayerAnswer record", "Field"),
    (Dossier, "## The Dossier object", "Field"),
    (Aggregate, "## The Dossier object", "`aggregate` field"),
]


def model_types(model) -> dict[str, object]:
    """Every name the model puts in JSON, with its Python type: fields under their
    alias, minus input-only fields, plus computed fields."""
    types = {
        info.alias or name: info.annotation
        for name, info in model.model_fields.items()
        if not info.exclude
    }
    types.update(
        {name: info.return_type for name, info in model.model_computed_fields.items()}
    )
    return types


def allows_none(annotation) -> bool:
    return annotation is None or NoneType in get_args(annotation)


@pytest.mark.parametrize(("model", "heading", "first_column"), TABLES, ids=lambda x: getattr(x, "__name__", None))
def test_field_names_match_the_spec(model, heading, first_column):
    assert sorted(model_types(model)) == sorted(spec_table(heading, first_column))


@pytest.mark.parametrize(("model", "heading", "first_column"), TABLES, ids=lambda x: getattr(x, "__name__", None))
def test_nullability_matches_the_spec(model, heading, first_column):
    spec = spec_table(heading, first_column)
    types = model_types(model)
    mismatched = {
        name: cells[0]
        for name, cells in spec.items()
        if ("or null" in cells[0]) != allows_none(types[name])
    }
    assert mismatched == {}


def test_required_matches_the_parcel_table():
    spec = spec_table("## The Parcel object", "Field")
    required = {name for name, cells in spec.items() if cells[1] == "yes"}
    assert required == {
        name for name, info in Parcel.model_fields.items() if info.is_required()
    }


def test_the_answer_fixture_is_the_specs_example(answer_json):
    assert answer_json == spec_example("## The LayerAnswer record")
