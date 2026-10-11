# Parcel data source

**ID**: `[s-8df673]`
**Status**: planned
**Phase**: Phase 0 — "One Parcel, Every Answer"

Reads Maricopa parcels through the parcel port, with the shared ArcGIS REST client and fixture harness, all six `maricopa` methods, and the `regrid` stub.

**Kind:** feature. The import graph orders the commits: the client and the fixture harness, then the adapter's field mapping, then its queries.
**Legs:** each adds one class of thing a red suite can blame: transport, field mapping, query construction.
- a — the ArcGIS REST client (paging, errors, retries, timeouts, per-host concurrency, User-Agent, the `maxRecordCount` read), and the fixture harness that records, replays and runs live, keeping response bodies and never request headers.
- b — the `maricopa` field mapping behind `get_by_id`, `get_by_point` and `get_by_bbox`, with county routing, the `regrid` stub, the region ↔ adapter coverage check, and the spec's area check on the demo parcel. The port's behavior table gets tests for these three methods: `None` or an empty result when nothing is found, the same for a county or point outside `coverage`, `SourceUnavailable` on an upstream error, timeout or 429/5xx after retries, and `limit` parcels with `truncated=True` when more match.
      (Pulled from Housekeeping, 2026-10-03.)
- c — `get_by_owner`, `get_by_deed` and `get_recent_sales`, its acreage floor and newest-first order included, with the spec's Maricopa fixture checks as tests that also run against the live service, and the port's behavior-table tests for these three methods, as in leg b.

**Entry gate:** required, all owned by [s-faab97]:
- [s-faab97-d] before leg a: the client reads `contact`, timeouts, retries and concurrency from app config.
- [s-faab97-a], [s-faab97-b] and [s-faab97-c] before leg b: the adapter builds `Parcel`s, normalizes APNs and owner names, and computes `computed_acres` in the measurement CRS.
- [s-faab97-d] before leg b as well: routing reads the region files, and `regrid` reads its coverage from app config.

**Why now** Every layer answers about a `Parcel`, and every live layer talks to ArcGIS REST through this sprint's client. Later sprints record their fixtures with its harness, around the demo-parcel geometry it records. Waiting also lets the live service drift from the fixture checks the spec observed on 2026-09-29.

**Decision** (2026-10-01): a spec edit, made before the ArcGIS client is coded. A failed metadata read (`maxRecordCount`) doesn't stop startup. The read is retried when the source is first used, and while it keeps failing the source is unavailable: `SourceUnavailable` from an adapter, an `unavailable` answer from a layer.

**Watch**
- (leg a) Send the spec's ArcGIS REST conventions on every query, with a test that reads the request's params: `f=geojson`, `returnZ` and `returnM` false, `inSR=4326`.
- (leg b) Build each `Parcel` by serializing the mapped record and calling `Parcel.model_validate_json`, as test_parcel.py's `load()` does. Strict mode rejects geometry passed in as Python objects: lists from `resp.json()` and tuples from shapely's `mapping()` both fail ([s-faab97] Decisions). Serialize with `pydantic_core.to_json`, since `json.dumps` can't handle datetimes.
- (leg b) Map a blank source value, empty or whitespace only, to null on every nullable field, and log and skip a record with a blank required field, like an APN mismatch. Put a `"   "` value in the fixtures (D6).
- (leg b) Check each adapter's name against the spec's `name@version` grammar when adapters register, so a bad name stops startup (D10).
- (leg b) Test that every fixture parcel's `owner_name_normalized` equals `normalize_owner(owner_name_raw)`. The Parcel model enforces two of the spec's three owner rules: no normalized name when the owner is blank or redacted. The third needs [s-faab97-b]'s `normalize_owner`, which the contract doesn't import.
- (leg b) Skip a record whose geometry has zero area with a log line, and don't fail the page. The Parcel model rejects `computed_acres` of 0, so such a record can't be built.
- (leg a) Raise `SourceUnavailable` with a message that starts with the adapter's `name`, chained to the upstream error: `raise SourceUnavailable("maricopa: read timed out") from error`. Never put request parameters in the message: it becomes a caveat, caveats reach the CSV's Flags column, and an owner query carries a name. Test the prefix, that `__cause__` is the upstream error, and that the message of a failed owner search doesn't contain the query (D30).
- (leg b) Adapters are plain classes that match `ParcelSource` by shape. Never subclass it: an unwritten method would run the protocol's empty body and return `None` with no error. That covers the `regrid` stub (D26).
- (leg b) One test per adapter class: every name in `typing.get_protocol_members(ParcelSource)` is in the class's own `vars()` or set in its `__init__`, and `ParcelSource` is not in its `__mro__` (D26).
- (leg b) Set `name`, `version` and `coverage` as plain class attributes or in `__init__`. `ClassVar`, `Final`, a read-only `@property` and a frozen dataclass don't satisfy the protocol under pyright (D25).
- (leg b) `Page.parcels` is a tuple. Collect parcels in a list and build each `Page` once, with `tuple(...)`. `get_by_point` keeps returning a list (D24).
- (legs b and c) In the behavior-table tests, test the boundary: exactly `limit` matches gives `limit` parcels with `truncated=False`, and `limit` + 1 matches gives `limit` parcels with `truncated=True`. `limit` is at least 1, and an adapter may assume it (D27).
