import dataclasses
import inspect
import typing
from datetime import date

import pytest

from onebigmap.contract.parcel import Parcel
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


def test_bbox_is_four_floats():
    assert BBox == tuple[float, float, float, float]


@pytest.mark.parametrize("method", list(SPEC))
def test_method_signatures_match_the_spec(method):
    parameters, returns = SPEC[method]
    function = getattr(ParcelSource, method)
    assert inspect.iscoroutinefunction(function)
    names = list(inspect.signature(function).parameters)
    assert names == ["self"] + [name for name, _ in parameters]
    hints = typing.get_type_hints(function)
    assert {name: hints[name] for name, _ in parameters} == dict(parameters)
    assert hints["return"] == returns


def test_the_protocol_has_exactly_the_six_methods():
    methods = {
        name
        for name, member in vars(ParcelSource).items()
        if inspect.iscoroutinefunction(member)
    }
    assert methods == set(SPEC)


def test_the_protocol_attributes():
    assert typing.get_type_hints(ParcelSource) == {
        "name": str,
        "version": str,
        "coverage": frozenset[str],
    }


def test_page_is_frozen():
    page = Page(parcels=[], truncated=False)
    with pytest.raises(dataclasses.FrozenInstanceError):
        page.truncated = True


def test_page_fields():
    assert [(f.name, f.type) for f in dataclasses.fields(Page)] == [
        ("parcels", list[Parcel]),
        ("truncated", bool),
    ]


def test_source_unavailable_is_an_exception():
    assert issubclass(SourceUnavailable, Exception)
