"""GeoJSON Polygon and MultiPolygon in CRS84, 2D (interface spec, The Parcel object).

The model checks shape only: closed rings of at least four positions, two coordinates
each, inside CRS84's bounds. Winding order and validity are left alone; Esri returns
clockwise rings, and assessor polygons are sometimes slightly invalid, so the geometry
module repairs them before measuring.

(See docs/field-guide.md#geometry-geojson-crs84.)
"""

from typing import Annotated, Literal

from pydantic import AfterValidator, Field

from onebigmap.contract.fields import ContractModel

Longitude = Annotated[float, Field(ge=-180, le=180)]
Latitude = Annotated[float, Field(ge=-90, le=90)]
Position = tuple[Longitude, Latitude]


def _closed(ring: list[Position]) -> list[Position]:
    if ring[0] != ring[-1]:
        raise ValueError("a linear ring must end where it starts")
    return ring


LinearRing = Annotated[list[Position], Field(min_length=4), AfterValidator(_closed)]


class Polygon(ContractModel):
    type: Literal["Polygon"]
    coordinates: Annotated[list[LinearRing], Field(min_length=1)]


class MultiPolygon(ContractModel):
    type: Literal["MultiPolygon"]
    coordinates: Annotated[
        list[Annotated[list[LinearRing], Field(min_length=1)]], Field(min_length=1)
    ]


Geometry = Annotated[Polygon | MultiPolygon, Field(discriminator="type")]
