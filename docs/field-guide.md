# Field guide

Domain terms a reviewer may not know, how they relate, and where they bite. Decisions live in `decisions/`; this file explains the ground they stand on.

## Geometry (GeoJSON, CRS84)

Used by: `onebigmap/contract/geojson.py`, the geometry module.

**CRS84 means GPS coordinates, longitude first.** CRS84 is WGS84 (the datum GPS uses) with axes ordered (lon, lat). GeoJSON (RFC 7946) requires this order, so every `Position` is `(lon, lat)`. Its twin, EPSG:4326, is the same datum with latitude first, which is where most swapped-coordinate bugs come from.

**Rings nest into polygons.** A ring is a closed loop of points: the last position repeats the first. Each level is a list of the level below.

| Level | A list of | Parcel example |
|---|---|---|
| Position | 2 numbers (lon, lat) | one surveyed corner |
| LinearRing | ≥4 positions | a boundary you can walk around |
| Polygon | ≥1 rings | ring 1 is the outer edge; any more are holes (another owner's lot cut out of the middle) |
| MultiPolygon | ≥1 polygons | one parcel in separate pieces (split by a canal or road) |

Why ≥4: a triangle has 3 corners, plus the repeated first point that closes it.

**Esri** is the company behind ArcGIS, the dominant GIS software. The Maricopa County Assessor, like most US counties, serves parcels from ArcGIS servers, so Esri conventions arrive with the data.

**Winding order** is the direction a ring is walked. RFC 7946 asks for counterclockwise outer rings and clockwise holes; Esri does the reverse. The spec also tells readers not to reject polygons over winding, so the contract accepts either and the geometry module normalizes it.

**Invalid** polygons break the geometry rules, most often by crossing themselves (a bowtie). Assessor polygons are sometimes slightly invalid. The contract lets them through; the geometry module repairs them before measuring area.