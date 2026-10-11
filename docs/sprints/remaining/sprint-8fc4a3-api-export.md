# HTTP API and CSV export

**ID**: `[s-8fc4a3]`
**Status**: planned
**Phase**: Phase 0 — "One Parcel, Every Answer"

Serves `/dossier`, `/portfolio`, `/parcels` and `/export` exactly as the spec's HTTP table describes them, including the projection-driven CSV that withholds contact columns.

**Kind:** feature. The import graph orders the commits: the JSON routes on top of the assembler, then the CSV renderer over the same dossier.
**Legs:** each adds one class of thing a red suite can blame: the HTTP surface, then CSV rendering.
- a — `/dossier`, `/portfolio` and `/parcels` per the spec's HTTP table: the APN and limit rules, 404 for any missing parcel, 503 per the decision below, the error body, an OpenAPI document that matches the table, and README instructions for installing, configuring and running the service.
- b — `/export`: the projection's paths rendered as cells, the reserved `_.caveats` and `_.flags`, default headers, the Number formats, and contact columns left blank unless the region's terms permit them, with the reason in `_.flags`. One row per parcel in request order, served as `text/csv; charset=utf-8`.

**Entry gate:** required:
- [s-2dd81c-a], [s-2dd81c-b] and [s-2dd81c-c] before leg a: the assembler, the cache that keeps `/dossier` up through an outage, and the startup wiring the app is built on.
- [s-973fce-a] before leg a: the owner partition and blocks that `/portfolio` returns for an owner name.
- [s-faab97-a] and [s-faab97-d] before leg b: the Number formats every cell uses, and the projection file with its contact marking.

**Why now** The routes are the deliverable: they're what an existing GIS portal would call, and the viewer is built only on them. `/export` is where the third demo seam, contact columns withheld under the source's terms, becomes visible. The viewer and the demo pack wait on it.

**Decision** (2026-10-01): spec edits, made before the routes are coded.
- Each `/portfolio` block carries `parcels: [{apn_raw, apn_normalized}]` in place of `apns`, so the viewer joins on `apn_normalized` and displays `apn_raw`.
- In Phase 0, `/parcels` and `/portfolio` need the live parcel source and return 503 without it. Only `/dossier` falls back to the cache; the demo's pre-flight covers the other two.

**Watch**
- (leg a) Declare each `limit` with both bounds, as in `Query(ge=1, le=2000)` for `/portfolio` and `Query(ge=1, le=5000)` for `/parcels`. A limit under 1 is a 422, like a limit over its maximum, and the port may assume `limit` is at least 1 (D27).
- (leg b) The CSV writer formats each number by its resolved unit, and each integer with no unit as its digits (D3).
- (leg b) Add `unit=None` to `format_number` for numbers with no unit: an `int` renders as its digits, and a `float` raises. Route every CSV number through it, never through `str()`.
