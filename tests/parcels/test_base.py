"""The parcel port against the code block in docs/interface-spec.md.

The tests read the block under "## Parcel source port" and compare `base.py` with it,
so a signature changed on one side and not the other fails here. Annotations are
evaluated in `base.py`'s own namespace and compared as types, not as text.

If the block's layout changes, this file errors while pytest collects it, and pytest
then runs no test at all. Fix the parser to match the spec, never the other way round.
"""

import ast
import dataclasses
import inspect
import typing
from pathlib import Path

import pytest

from onebigmap.parcels import base
from onebigmap.parcels.base import BBox, Page, ParcelSource, SourceUnavailable

SPEC = Path(__file__).parents[2] / "docs" / "interface-spec.md"
HEADING = "## Parcel source port"


def spec_section() -> str:
    """The spec's text from `HEADING` to the next `## ` heading."""
    text = SPEC.read_text(encoding="utf-8")
    section = text[text.index(f"\n{HEADING}\n") + 1 :]
    return section[: section.index("\n## ")]


def spec_block() -> dict[str, ast.stmt]:
    """The first `python` block in the section, as top-level name → its statement."""
    section = spec_section()
    block = section[section.index("```python\n") + len("```python\n") :]
    named = {}
    for node in ast.parse(block[: block.index("\n```")]).body:
        name = node.targets[0].id if isinstance(node, ast.Assign) else node.name
        named[name] = node
    return named


def evaluated(node: ast.expr) -> object:
    """An annotation from the spec, as the type it names inside `base.py`."""
    return eval(ast.unparse(node), vars(base))


def annotated(cls: ast.ClassDef) -> dict[str, object]:
    """A class's annotated names → their types, in the order the spec lists them."""
    return {
        node.target.id: evaluated(node.annotation)
        for node in cls.body
        if isinstance(node, ast.AnnAssign)
    }


BLOCK = spec_block()
METHODS = {
    node.name: node
    for node in BLOCK["ParcelSource"].body
    if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
}
ATTRIBUTES = annotated(BLOCK["ParcelSource"])


def test_the_spec_block_names_what_base_exports():
    assert list(BLOCK) == ["BBox", "Page", "SourceUnavailable", "ParcelSource"]
    assert sorted(BLOCK) == base.__all__
    # What the spec writes on and above each class line.
    classes = {name: node for name, node in BLOCK.items() if isinstance(node, ast.ClassDef)}
    assert {
        name: ([ast.unparse(d) for d in node.decorator_list], [ast.unparse(b) for b in node.bases])
        for name, node in classes.items()
    } == {
        "Page": (["dataclass(frozen=True)"], []),
        "SourceUnavailable": ([], ["Exception"]),
        "ParcelSource": ([], ["Protocol"]),
    }
    # The block declares fields and attributes. It never gives one a value.
    assert [
        ast.unparse(node)
        for cls in classes.values()
        for node in cls.body
        if isinstance(node, ast.AnnAssign) and node.value
    ] == []

    # Nothing else in a class body: no plain assignment, no method on `Page`. A body of
    # `...`, `pass` or a docstring says nothing, so it isn't read.
    def filler(node: ast.stmt) -> bool:
        return isinstance(node, ast.Pass) or (
            isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
        )

    assert {
        name: [type(node).__name__ for node in cls.body if not filler(node)]
        for name, cls in classes.items()
    } == {
        "Page": ["AnnAssign"] * 2,
        "SourceUnavailable": [],
        "ParcelSource": ["AnnAssign"] * 3 + ["AsyncFunctionDef"] * 6,
    }


def test_bbox_matches_the_spec():
    assert BBox == evaluated(BLOCK["BBox"].value) == tuple[float, float, float, float]


@pytest.mark.parametrize("method", list(METHODS))
def test_method_signatures_match_the_spec(method):
    spec = METHODS[method]
    # The spec's side: plain arguments only, no default, no decorator.
    assert ast.unparse(spec.args) == ", ".join(ast.unparse(arg) for arg in spec.args.args)
    assert spec.decorator_list == []
    function = vars(ParcelSource)[method]
    # A plain method: a staticmethod or classmethod here would not be a function.
    assert inspect.isfunction(function)
    assert inspect.iscoroutinefunction(function) == isinstance(spec, ast.AsyncFunctionDef)
    signature = inspect.signature(function).parameters
    assert list(signature) == [arg.arg for arg in spec.args.args]
    # Every argument may be passed by position or by name, and none is optional.
    assert {p.kind for p in signature.values()} == {inspect.Parameter.POSITIONAL_OR_KEYWORD}
    assert [p.name for p in signature.values() if p.default is not p.empty] == []
    expected = {arg.arg: evaluated(arg.annotation) for arg in spec.args.args[1:]}
    expected["return"] = evaluated(spec.returns)
    assert typing.get_type_hints(function) == expected


def test_the_protocol_has_exactly_the_specs_members():
    # get_protocol_members sees a method that isn't async, which a walk over
    # coroutine functions would miss.
    assert len(METHODS) == 6
    assert typing.is_protocol(ParcelSource)
    assert typing.get_protocol_members(ParcelSource) == set(METHODS) | set(ATTRIBUTES)


def test_the_protocol_attributes():
    assert typing.get_type_hints(ParcelSource) == ATTRIBUTES
    assert list(ATTRIBUTES) == ["name", "version", "coverage"]
    # Declared, never given a value: a default here would be inherited by nothing,
    # since adapters don't subclass the protocol.
    assert [name for name in ATTRIBUTES if name in vars(ParcelSource)] == []


def test_page_is_frozen():
    page = Page(parcels=(), truncated=False)
    with pytest.raises(dataclasses.FrozenInstanceError):
        page.truncated = True


def test_page_fields():
    fields = dataclasses.fields(Page)
    assert {f.name: f.type for f in fields} == annotated(BLOCK["Page"])
    assert [f.name for f in fields] == list(annotated(BLOCK["Page"])) == ["parcels", "truncated"]
    missing = dataclasses.MISSING
    assert [f.name for f in fields if (f.default, f.default_factory) != (missing, missing)] == []


def test_pages_compare_by_value():
    assert Page(parcels=(), truncated=True) == Page(parcels=(), truncated=True)
    assert Page(parcels=(), truncated=True) != Page(parcels=(), truncated=False)


def test_source_unavailable_is_a_plain_exception():
    # Directly under Exception, so an `except TimeoutError` or `except OSError`
    # written for something else never swallows it.
    assert SourceUnavailable.__bases__ == (Exception,)
    assert ast.unparse(BLOCK["SourceUnavailable"].bases[0]) == "Exception"


def test_the_module_exports():
    assert base.__all__ == ["BBox", "Page", "ParcelSource", "SourceUnavailable"]


def test_the_docstring_carries_the_specs_situation_table():
    section = spec_section()
    table = section[section.index("| Situation |") :].split("\n\n")[0].splitlines()
    assert len(table) == 6
    assert [line for line in base.__doc__.splitlines() if line.startswith("|")] == table
