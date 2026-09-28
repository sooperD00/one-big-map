# Interface spec

The objects that cross boundaries in One Big Map: parcels, layer answers, dossiers, config files, cache keys.

**What belongs in this file.** Anything that changes when the code changes. Field names, types, enums, function signatures, file formats, the layer registry.

**What belongs in [`design.md`](design.md).** Why any of it is shaped this way. If you are about to write the word *because*, it goes in the other file.

---

## Parcel identity

An APN is assigned per county and collides across counties. The key is the pair.

```
parcel_id = (county_fips, apn_normalized)
```

Maricopa County is FIPS `04013`. A parcel is `("04013", "50385011")`, never `"50385011"`.

`apn_normalized` strips dashes, dots and whitespace. `apn_raw` preserves the source string exactly. Joins use the normalized form only.

## Coordinate reference systems

| Purpose | CRS |
| --- | --- |
| Transport, storage, API responses | EPSG:4326 |
| Area, distance, buffer in Maricopa | EPSG:26949 (NAD83 Arizona Central, metres) |
| Maricopa source geometry as served | EPSG:2223 (Arizona Central, US survey feet) |

The measurement CRS is a per-region config value, not a constant. Adding a second state changes this table.

No area, length, or distance is computed in EPSG:4326 or EPSG:3857.

## The Parcel object

Produced by a parcel source adapter. Every adapter produces this shape regardless of what its upstream looks like.

| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| `county_fips` | string | yes | Supplied by the adapter, not the upstream |
| `apn_normalized` | string | yes | |
| `apn_raw` | string | yes | Exactly as the source gave it |
| `geometry` | GeoJSON Polygon or MultiPolygon | yes | EPSG:4326 |
| `computed_acres` | float | yes | From `geometry`, in the region's measurement CRS |
| `owner_name_raw` | string | yes | Unmodified |
| `owner_name_normalized` | string | yes | Per the transform below |
| `mail_address` | object or null | no | Structured when available |
| `legal_acres` | float or null | no | The source's own acreage figure |
| `last_sale_date` | date or null | no | |
| `last_sale_price` | int or null | no | |
| `zoning` | string or null | no | The source's string, uninterpreted |
| `source_name` | string | yes | |
| `source_fetched_at` | datetime | yes | |

Optional fields are `None` when absent, never `""` and never `0`.

`legal_acres` and `computed_acres` are both reported and are not reconciled. A disagreement above 2% is surfaced as a caveat on the ownership layer.

### Owner name normalization

Deterministic, versioned, recorded on any answer that depends on it.

1. Uppercase, collapse internal whitespace, strip trailing punctuation.
2. Normalize entity suffixes: `L.L.C.` → `LLC`, `LIMITED PARTNERSHIP` → `LP`, `INCORPORATED` → `INC`.
3. Strip leading articles.
4. Do **not** merge trustee variants. `SMITH JOHN TR` and `SMITH JOHN` stay separate.

Rollup returns exact matches under `matched` and near-misses under an edit-distance threshold under `candidates`, as two separate lists.

## Parcel source adapter

```python
class ParcelSource(Protocol):
    name: str
    version: str

    def get_by_id(self, county_fips: str, apn: str) -> Parcel | None: ...
    def get_by_point(self, lon: float, lat: float) -> Parcel | None: ...
    def get_by_bbox(self, bbox: BBox, limit: int) -> list[Parcel]: ...
    def get_by_owner(self, county_fips: str, owner_query: str) -> list[Parcel]: ...
```

Implementations: `maricopa` (free public ArcGIS REST), `corelogic` (licensed, not implemented).

## The LayerAnswer record

Every layer returns this and nothing else.

```json
{
  "layer": "slope",
  "question": "Is the grade buildable?",
  "value": 2.3,
  "units": "percent",
  "statistic": "mean",
  "verdict": "pass",
  "threshold_set": "solar-utility-scale@0.3.0",
  "rule": "mean_slope_pct <= 5",
  "source": "USGS 3DEP Bare Earth DEM",
  "source_date": "2026-05-18",
  "fetched_at": "2026-09-17T19:04:11Z",
  "resolution_m": 10,
  "positional_error_m": 3,
  "method": "zonal mean over parcel polygon, inward buffer 10 m",
  "caveats": [],
  "detail": { "max_slope_pct": 11.4, "pct_area_over_5": 3.1 }
}
```

| Field | Type | Notes |
| --- | --- | --- |
| `layer` | string | Registry key. Stable, machine-facing |
| `question` | string | Plain-English question. Used as the export column header |
| `value` | number, string, bool, or null | `null` only when `verdict` is a no-answer |
| `units` | string or null | Always present when `value` is numeric |
| `statistic` | enum | `mean`, `max`, `min`, `fraction`, `count`, `categorical`, `boolean` |
| `verdict` | enum | See below |
| `threshold_set` | string | `name@semver` of the file that produced the verdict |
| `rule` | string | The rule that fired, in readable form. Text, not executable |
| `source` | string | Dataset name as its publisher names it |
| `source_date` | date | When the publisher last updated the data |
| `fetched_at` | datetime | When we pulled it |
| `resolution_m` | number or null | Cell size or nominal mapping scale |
| `positional_error_m` | number or null | Published horizontal accuracy, when one exists |
| `method` | string | How `value` was derived from `source` |
| `caveats` | list of string | Machine-generated flags |
| `detail` | object | Layer-specific extras. Free-form. No consumer may require a key from it |

### Verdict enum

| Verdict | Meaning |
| --- | --- |
| `pass` | Measured, inside the threshold |
| `flag` | Measured, near the threshold or partially violating |
| `fail` | Measured, outside the threshold |
| `unknown` | Source queried successfully, has no coverage here |
| `unavailable` | Source errored, timed out, or rate-limited |
| `not_applicable` | The question is meaningless for this parcel |

### Overlap fields

Any layer whose answer comes from a polygon intersection carries these in `detail`.

| Field | Type | Meaning |
| --- | --- | --- |
| `overlap_fraction` | float | Overlapping area ÷ parcel area |
| `overlap_acres` | float | Overlapping area in the measurement CRS |
| `buffered_fraction` | float | Overlap recomputed with the constraint polygon buffered outward by its own `positional_error_m` |
| `boundary_uncertain` | bool | True when `overlap_fraction` and `buffered_fraction` fall on opposite sides of the threshold |

**Rule.** When `boundary_uncertain` is true, `verdict` is `flag` regardless of which side the unbuffered number fell on, and `caveats` gains a line naming the layer and the error figure.

Distance layers follow the same rule: a threshold comparison inside the source's positional error returns `flag`.

## Layer adapter

```python
class Layer(Protocol):
    key: str
    question: str
    version: str
    freshness_class: Literal["volatile", "slow", "static", "frozen"]

    async def answer(self, parcel: Parcel, thresholds: ThresholdSet) -> LayerAnswer: ...
```

## Layer registry

| `layer` | Question | Source | Resolution / accuracy |
| --- | --- | --- | --- |
| `ownership` | Who owns it, and where do we mail them? | Maricopa Assessor, MaricopaDynamicQueryService layer 3 | Parcel |
| `owner_portfolio` | What else do they own nearby? | Same, grouped on `OWNER_NAME` | Parcel |
| `comps` | What has similar land traded for? | Same, `SALE_DATE` and `SALE_PRICE` | Parcel |
| `slope` | Is the grade buildable? | USGS 3DEP Bare Earth DEM, Slope function | 10 m cell |
| `flood` | Is it in a flood zone? | FEMA NFHL | Tens of metres |
| `hydrology` | Are there streams or water bodies? | USGS NHD | 1:24,000 |
| `wetlands` | Are there mapped wetlands? | USFWS NWI | Photo-interpreted, not a delineation |
| `species` | Any listed-species risk? | USFWS IPaC | Range-level, async |
| `federal_land` | Is it federal, state trust, or private? | BLM Surface Management Agency | Varies |
| `transmission` | How far to the nearest line and substation? | HIFLD mirror | 2022 compilation, no published accuracy |
| `permits` | What permits are required? | None | Returns `unknown` with the jurisdiction named |

### Freshness classes

| Class | Layers | Cache TTL |
| --- | --- | --- |
| `volatile` | `ownership`, `owner_portfolio`, `comps` | 24 hours |
| `slow` | `flood`, `wetlands`, `federal_land`, `species` | 30 days |
| `static` | `slope`, `hydrology` | Until source version changes |
| `frozen` | `transmission` | Pinned snapshot, date surfaced in the UI |

### Source terms

Maricopa's open data terms prohibit download for commercial intent or resale absent a sublicensing agreement. HIFLD transmission data is restricted at DHS; public mirrors are roughly 2022 vintage.

## The Dossier object

```json
{
  "parcels": [ { "...Parcel..." } ],
  "answers": [ { "...LayerAnswer..." } ],
  "threshold_set": "solar-utility-scale@0.3.0",
  "worst_verdict": "flag",
  "verdict_counts": { "pass": 6, "flag": 2, "unknown": 1, "unavailable": 0 },
  "served_from_cache": true,
  "assembled_at": "2026-09-17T19:04:12Z"
}
```

`parcels` is a list. N=1 is the common case. Aggregate answers over N>1 (total acres, union of permit requirements, worst-case slope) are defined here and stubbed in the implementation.

`worst_verdict` is a computed convenience and is never displayed without `verdict_counts` beside it.

## Cache

```
key = (layer, parcel_id, geometry_hash, threshold_set_version, adapter_version)
```

A served record keeps its original `fetched_at`. The dossier envelope carries `served_from_cache`.

TTL is per freshness class, per the table above.

**Upstream courtesy.** Back off on 429 and 5xx. Identify the client in a `User-Agent`. Maricopa's service returns at most 2,000 features per request, so bbox reads page rather than assume.

## Threshold file format

`config/thresholds/<name>.yaml`

```yaml
name: solar-utility-scale
version: 0.3.0
technology: solar_pv
notes: Starting values. Not confirmed by anyone at Invenergy.

slope:
  pass: mean_slope_pct <= 5
  flag: mean_slope_pct <= 8
  fail: otherwise
  confidence: guess

flood:
  fail_zones: [A, AE, AO, AH, V, VE]
  flag_overlap_fraction: 0.02
  confidence: guess

parcel_size:
  min_contiguous_acres: 1000
  confidence: guess

transmission:
  pass_distance_m: 3000
  flag_distance_m: 8000
  confidence: guess
```

`confidence` is one of `guess`, `sourced` (published siting guide, citation required), `customer` (stated by the organization using it). Threshold sets are per-technology. Changing a threshold produces a new version; cached answers keep the version that produced them.

## Column projection format

`config/projections/<name>.yaml`

```yaml
name: land-screening-v1
confidence: GUESS
columns:
  - { header: APN,            from: parcel.apn_raw }
  - { header: Owner,          from: parcel.owner_name_raw }
  - { header: Mail address,   from: parcel.mail_address }
  - { header: Acres (legal),  from: parcel.legal_acres }
  - { header: Acres (calc),   from: parcel.computed_acres }
  - { header: Owner total ac, from: owner_portfolio.detail.total_acres }
  - { header: Largest block,  from: owner_portfolio.detail.largest_contiguous_acres }
  - { header: Mean slope %,   from: slope.value }
  - { header: Slope,          from: slope.verdict }
  - { header: Flood zone,     from: flood.detail.zones }
  - { header: Flood,          from: flood.verdict }
  - { header: Wetlands,       from: wetlands.verdict }
  - { header: Species,        from: species.verdict }
  - { header: Land status,    from: federal_land.value }
  - { header: Tx distance m,  from: transmission.value }
  - { header: Last sale,      from: comps.detail.last_sale_date }
  - { header: Last price,     from: comps.detail.last_sale_price }
  - { header: Flags,          from: _.caveats }
```

`from` is a dotted path into the dossier. `parcel.*` reads the Parcel object, `<layer>.*` reads that layer's LayerAnswer, `_.caveats` collects caveats across all answers.

This column set is unconfirmed. See [`design.md`](design.md) for how it gets corrected.

## HTTP API

| Route | Returns |
| --- | --- |
| `GET /dossier?county=04013&apn=50385011&thresholds=solar-utility-scale` | Dossier |
| `GET /portfolio?county=04013&owner=<query>` | Parcel list, `matched` and `candidates`, with contiguity summary |
| `GET /export?...&projection=land-screening-v1` | CSV per the projection |
| `GET /parcels?bbox=...` | Parcel list, geometry only |
