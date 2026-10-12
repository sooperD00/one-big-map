import dataclasses
import inspect
import typing
from datetime import date

import pytest

from onebigmap.contract import Parcel
from onebigmap.parcels import base
from onebigmap.parcels.base import BBox, Page, ParcelSource, SourceUnavailable

# The spec's six signatures, parameter by parameter, after `self`.
SPEC = {
    "get_by_id": ([("county_fips", str), ("apn_normalized", str)], Parcel | None),
    "get_by_point": ([("lon", float), ("lat", float)], list[Parcel]),
    "get_by_bbox": ([("bbox", BBox), ("limit", int)], Page),
    "get_by_owner": ([("county_fips", str), ("owner_query", str), ("limit", int)], Page),
    "get_by_deed": ([("county_fips", str), ("deed_id", str), ("limit", int)], Page),
    "get_recent_sales": (
        [
            ("county_fips", str),
            ("bbox", BBox),
            ("since", date),
            ("min_assessor_acres", float),
            ("limit", int),
        ],
        Page,
    ),
}

# The spec's three attributes, each with its type.
ATTRIBUTES = {"name": str, "version": str, "coverage": frozenset[str]}


def test_bbox_is_four_floats():
    assert BBox == tuple[float, float, float, float]


@pytest.mark.parametrize("method", list(SPEC))
def test_method_signatures_match_the_spec(method):
    parameters, returns = SPEC[method]
    function = vars(ParcelSource)[method]
    # A plain method: a staticmethod or classmethod here would not be a function.
    assert inspect.isfunction(function)
    assert inspect.iscoroutinefunction(function)
    signature = inspect.signature(function).parameters
    assert list(signature) == ["self"] + [name for name, _ in parameters]
    # Every argument may be passed by position or by name, and none is optional.
    assert {p.kind for p in signature.values()} == {inspect.Parameter.POSITIONAL_OR_KEYWORD}
    assert [p.name for p in signature.values() if p.default is not p.empty] == []
    hints = typing.get_type_hints(function)
    assert {name: hints[name] for name, _ in parameters} == dict(parameters)
    assert hints["return"] == returns


def test_the_protocol_has_exactly_its_nine_members():
    # get_protocol_members sees a method that isn't async, which a walk over
    # coroutine functions would miss.
    assert typing.is_protocol(ParcelSource)
    assert typing.get_protocol_members(ParcelSource) == set(SPEC) | set(ATTRIBUTES)


def test_the_protocol_attributes():
    assert typing.get_type_hints(ParcelSource) == ATTRIBUTES
    # Declared, never given a value: a default here would be inherited by nothing,
    # since adapters don't subclass the protocol.
    assert [name for name in ATTRIBUTES if name in vars(ParcelSource)] == []


def test_page_is_frozen():
    page = Page(parcels=(), truncated=False)
    with pytest.raises(dataclasses.FrozenInstanceError):
        page.truncated = True


def test_page_fields():
    fields = dataclasses.fields(Page)
    assert [(f.name, f.type) for f in fields] == [
        ("parcels", tuple[Parcel, ...]),
        ("truncated", bool),
    ]
    missing = dataclasses.MISSING
    assert [f.name for f in fields if (f.default, f.default_factory) != (missing, missing)] == []


def test_pages_compare_by_value():
    assert Page(parcels=(), truncated=True) == Page(parcels=(), truncated=True)
    assert Page(parcels=(), truncated=True) != Page(parcels=(), truncated=False)


def test_source_unavailable_is_a_plain_exception():
    assert issubclass(SourceUnavailable, Exception)
    # Directly under Exception, so an `except TimeoutError` or `except OSError`
    # written for something else never swallows it.
    assert SourceUnavailable.__bases__ == (Exception,)


def test_the_module_exports():
    assert base.__all__ == ["BBox", "Page", "ParcelSource", "SourceUnavailable"]
