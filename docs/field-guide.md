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

## Parcels (assessor data)

Used by: `onebigmap/contract/parcel.py`, the parcel adapters, `ownership`, `owner_portfolio`, `comps`.

**An APN is unique only within its county.** APN is the Assessor's Parcel Number. Each county assigns its own, so the same number can name two parcels in two counties. A parcel's ID is the pair `(county_fips, apn_normalized)`. A letter suffix, as in `101-09-018A`, marks a piece split off an older parcel.

**A county FIPS code is a string with a leading zero.** FIPS codes are federal identifiers: two digits for the state (`04`, Arizona) and three for the county (`013`, Maricopa). The leading zero is part of the code. Excel displays `04013` as `4013`, and YAML reads an unquoted `04013` as the octal number 2059, so the code stays a quoted string everywhere.

**PLSS places land on the federal survey grid.** The Public Land Survey System covers 30 states, Arizona included. It divides land into townships 6 miles on a side, each holding 36 sections of one square mile, or 640 acres. The demo parcel's `plss` value, `9 4N 5W`, reads: section 9 of the township in the fourth row north and fifth column west of Arizona's initial point, where the Gila and Salt Rivers meet southwest of Phoenix. The demo parcel is one whole section.

**Two acreages, never reconciled.** `assessor_acres` is the tax roll's figure. `computed_acres` is the area of the parcel's geometry, measured in the region's measurement CRS. Neither is a survey. The demo parcel shows 640.00 on the roll, a section's nominal size, and measures 640.48. The `ownership` answer adds a caveat when the gap passes a threshold. Never measure area in Web Mercator, which inflates it by 1 ÷ cos²(latitude), 1.45× here: the Assessor's own `Shape_Area` field puts the demo parcel at 927.9 acres.

**A sale price belongs to the deed, not the parcel.** One deed can convey many parcels, and the Assessor records the deed's total price on each one. The demo parcel's last sale shows $50,000,000. That deed carried 61 parcels and 33,445.6 acres, so the price works out to $1,495 an acre, not the $78,125 you get by dividing by 640. Comps group sales by deed for this reason (design.md, Why comps group by deed).

**Redacted owners stay redacted.** Arizona lets eligible people, such as judges and peace officers, withhold their names from public records, and the Assessor shows `REDACTED` in the owner field. The parcel keeps that raw text, sets `owner_redacted`, and gets no normalized name, so it never enters owner matching. Nothing fills the name in from another source.

**Jurisdiction decides who issues permits.** `jurisdiction` is the incorporated city or town the parcel sits in. Land outside every city and town is unincorporated, and the county issues its permits. The `permits` layer names the jurisdiction in its caveat.