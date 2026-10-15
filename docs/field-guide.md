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

**One point can sit inside many parcels.** Condominium units are separate parcels with their own APNs, drawn on the same footprint, one above another. A point inside the building is inside every unit's polygon, which is why a point lookup returns a list. "The parcel at this point" is the wrong question. A point on a lot line is inside both neighbors too (Parcel sources, below).

**Jurisdiction decides who issues permits.** `jurisdiction` is the incorporated city or town the parcel sits in. Land outside every city and town is unincorporated, and the county issues its permits. The `permits` layer names the jurisdiction in its caveat.

## Parcel sources (ports, caps, coverage)

Used by: `onebigmap/parcels/`, the port and its adapters, and the layers that read parcels: `ownership`, `owner_portfolio`, `comps`.

**ArcGIS "intersects" counts a touch.** Every spatial query the app sends to an ArcGIS server uses `spatialRel=esriSpatialRelIntersects` (interface spec, ArcGIS REST conventions). Esri defines it as the broadest relation: a feature matches if any spatial relationship is found, a shared boundary included. The narrower ones show what it isn't. `esriSpatialRelTouches` matches shapes that share a boundary and no interior, and `esriSpatialRelContains` only shapes wholly inside the query geometry. So a box query returns every parcel that crosses the box's edge, most of it outside, and every parcel whose lot line runs along that edge. A point on a lot line returns both neighbors. None of that is an adapter bug: the port's methods may over-return, and the engine re-filters ([Esri, esriSpatialRelEnum](https://developers.arcgis.com/enterprise-sdk/api-reference/net/esriSpatialRelEnum/)).

**A bounding box over-returns.** A bbox is a rectangle in degrees. A search radius is a circle in metres. The box drawn around the circle holds its corners, and the parcels in them are outside the radius. Every bbox result gets a second, exact filter in the region's measurement CRS, which is what the spec means by "may over-return; the engine re-filters".

**A capped answer looks complete.** An ArcGIS layer returns at most `maxRecordCount` features per request, 1,000 at Maricopa. When more matched, the response says `exceededTransferLimit: true` and still returns the features it has, so nothing fails. The adapter pages past that cap itself (interface spec, ArcGIS REST conventions). The port has a second cap, `limit`: past it, an adapter returns `limit` parcels and sets `truncated`. A count or a sum over a cut-off list is silently low, and `truncated` carries that fact up to a caveat. A `Page` is one capped result plus that flag. It is not one page of many: it has no page number, no cursor and no "next" ([Esri, Query (Feature Service/Layer)](https://developers.arcgis.com/rest/services-reference/enterprise/query-feature-service-layer/)).

**A deed lookup finds the current holders only.** The Assessor keeps each parcel's last sale, not its history. A deed lookup matches on that field, so a parcel the deed conveyed and someone has resold or split since no longer carries the deed's number, and nothing marks it as missing. The deed's acres come out low and its price per acre high. `comps` says so in a caveat on every answer (interface spec, `comps`; design.md, Why comps group by deed).

## Layer answers (verdicts, units, positional error)

Used by: `onebigmap/contract/answer.py`, `onebigmap/contract/enums.py`, every layer.

**A layer here is a question, not a map.** In GIS, a layer is one themed dataset tied to location, such as flood zones, wetlands or parcels. Layers stack like sheets of tracing paper, because they share coordinates. In this project a layer is a module that answers one question about one parcel from one source: `slope` answers "Is the grade buildable?" Eleven are registered (interface spec, Layer registry). Six read a map dataset: polygons for `flood`, `wetlands` and `land_status`, lines for `hydrology` and `transmission`, and a grid of cells for `slope`. Three read the parcel source and overlay nothing: `ownership`, `owner_portfolio` and `comps`. Two are stubs, `species` and `permits`, which read nothing and say so.

**Every layer returns the same record.** The map layers were compiled by different agencies, from different surveys, at different dates and resolutions, and they disagree about where things are (design.md, The problem underneath all three). So a layer never returns a bare value. It returns a LayerAnswer: the value with its units, verdict, source, dates, resolution, positional error, method and caveats, the same fields whether the question was about flood or slope. What only one layer knows goes in `detail`, under keys that layer documents. `layer` is the registry key, and `layer_version` is the version of the layer's logic that produced the answer, so two saved answers can be told apart after the logic changes. The record checks only the shape of that key. It can't know which layers are registered.

**A positional error figure is only as good as its basis.** Positional error is how far a mapped line may sit from the true line on the ground. `positional_error_basis` says where the figure came from: the publisher (`published`), the scale the map was compiled at (`map_scale`), or a guess in the layer registry (`assumed`). A `map_scale` figure comes from the National Map Accuracy Standards of 1947: on a map at 1:20,000 or smaller, 90% of well-defined points fall within 1/50 inch on the map. At 1:24,000 that is 480 inches on the ground, or 40 feet, the registry's 12.2 m. "Smaller scale" means a bigger number after the colon. Two limits bite. The standard covers well-defined points such as road intersections, and leaves out lines like timber lines and soil boundaries, so on a wetland edge treat 12.2 m as a floor. And it is a 90% figure, while the newer federal standard, NSSDA, reports at 95%, about 14% larger for the same data. The spec treats every figure as a 90% value. ([USGS Fact Sheet 171-99](https://pubs.usgs.gov/fs/1999/0171/report.pdf); [FGDC-STD-007.3-1998](https://www.fgdc.gov/standards/projects/accuracy/part3/chapter3).)

Four lines that look wrong and aren't:

| Term | What it is | Where it bites |
|---|---|---|
| `positional_error_m` and ε | The first is the constraint's own horizontal error. ε is the band the verdict uses | They are different numbers. ε adds the parcel's error in quadrature, `sqrt(parcel² + constraint²)`, and lives in `detail.epsilon_m`. For flood on a Maricopa parcel: 30 m and 30.4 m |
| A null `value` under `pass` or `fail` | A proximity layer that found nothing inside its search radius | It isn't a bug. The verdict is judged as if the distance were beyond the radius. `value`, `statistic` and `units` are all null, and `rule` states the bound in place of a value |
| `percent` | Slope gradient: rise ÷ run × 100 | Never a share. 45° is 100%, and steeper ground reads above 100. A share is a `fraction`, 0 to 1 |
| `fraction`, twice | Both a statistic and a unit | Flood and wetlands declare the pair (`fraction`, `fraction`): the share of the parcel that overlaps. It reads like a typo and is right |

## Dossiers (worst verdict, counts, digests)

Used by: `onebigmap/contract/dossier.py`, the assembler, the routes, the export.

**A dossier is the report an analyst gets back.** Ask about one parcel, or as many as 50 in one county, and the dossier is the whole reply: the parcels themselves, every layer's answer about each one, the threshold set that judged them, and a two-line summary on top. One parcel is the common case. It is the reply to one request, not a saved case file. The cache keeps parcels and answers, and a dossier is assembled from them each time (interface spec, Cache). A dossier saved as JSON is still the record two runs are compared by, because it names its threshold and region files by digest (design.md, commitment 3).

**The worst verdict ranks three verdicts and ignores five.** `worst_verdict` is `fail` if any answer failed, `flag` if none failed and one was flagged, `pass` if every ranked answer passed, and null when no answer is any of the three. So a dossier with one `pass` and ten `unavailable` answers reads `pass`. It looks like a bug, and it is the design: an unanswered question is not a worse answer, it is a different kind of row (design.md, Why there is no single overall verdict). That is why the worst verdict is never shown alone. `verdict_counts` sits beside it and lists all eight verdicts, zeros included, so the ten `unavailable` answers are in plain sight. Ranking `unavailable` above `fail` would let a slow server outrank a real finding about the land.

**The two summaries are computed, never typed in.** `worst_verdict` and `verdict_counts` are worked out from `answers` each time they are read, so they can't disagree with the answers under them. JSON may carry both on the way in. If it does, they must match what the answers give, or the record is rejected. That is what lets a dossier be written to JSON and read back as an equal object.

**A dossier is one county.** Every parcel in it has the same `county_fips`, and no parcel appears twice. The rule looks arbitrary without the domain. APN formats, parcel accuracy and data terms change at the county line, so a region file covers one county, and a dossier names one region file by its digest (design.md, Why a dossier is one county). The same APN can exist in two counties, which is why an answer names its parcel by the pair, county and APN, and never by the APN alone.

Five lines that look wrong and aren't:

| Term | What it is | Where it bites |
|---|---|---|
| `verdict_counts` over several parcels | One pool: every answer for every parcel | One `fail` among 550 answers doesn't say which parcel. The per-layer view is `aggregate.worst_verdict_by_layer`, and Phase 0 leaves `aggregate` null |
| `aggregate: null` | The site-level summary for several parcels: total acres, distinct owners, worst verdict per layer | Null for one parcel, by rule. Null for several too in this build, because nothing computes it yet. A non-null one isn't checked against its parcels ([t-056c84]) |
| `threshold_digest`, `region_digest` | The first 12 hex characters of the SHA-256 of a config file's bytes | 12 and not 64, on purpose, and not the 16 of the geometry hash. It marks an edit. It isn't security. It hashes bytes, so a whitespace-only edit changes it |
| A null `threshold_set` on an answer | The answer read no threshold key, as the two stubs do | It isn't a missing value. The dossier's own `threshold_set` is never null, and the model allows an answer exactly two things: the dossier's value, or null |
| `assembled_at` later than `fetched_at` | Three clocks: when the dossier was put together, when the app pulled an answer's data (`fetched_at`), and when the publisher last updated it (`source_date`) | An answer served from the cache keeps its original `fetched_at`, so it can be days older than the dossier around it. `source_date` can be years older still. None of that is a bug (design.md, Why two timestamps) |
