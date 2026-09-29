# Interface spec

The objects that cross boundaries in One Big Map: parcels, layer answers, dossiers, config files, cache keys.

**What belongs in this file.** Anything that changes when the code changes. Field names, types, enums, function signatures, file formats, the layer registry.

**What belongs in [`design.md`](design.md).** Why any of it is shaped this way. If you are about to write the word *because*, it goes in the other file.

**Links are citations.** Every fact the build depends on is written in this file. A link records where a fact came from. Nothing requires following it.

---

## Conventions

| Topic | Rule |
| --- | --- |
| Coordinates | `OGC:CRS84`: WGS 84, longitude then latitude. Used everywhere except the measurement step |
| Measurement | Area, length, distance, overlap and buffers are computed in the region's measurement CRS. Never in CRS84, never in EPSG:3857 |
| Units | Metres. Acres are international acres: 1 acre = 4,046.8564224 m². Money is US dollars; prices are whole dollars |
| Time | Dates are `YYYY-MM-DD`. Datetimes are UTC, ISO 8601, ending in `Z` |
| Absent values | `null`. Never `""`, never `0` |
| Upstream field names | Matched case-insensitively |

## Parcel identity

An APN is assigned per county and collides across counties. The key is the pair.

```
parcel_id = (county_fips, apn_normalized)
```

Maricopa County is FIPS `04013`. The demo parcel is `("04013", "50385011")`, never `"50385011"`.

| Part | Rule |
| --- | --- |
| `county_fips` | Five-character string. Leading zeros are kept |
| `apn_raw` | The parcel number as the source displays it. Maricopa: `503-85-011` |
| `apn_normalized` | `apn_raw` uppercased, with every character other than A–Z and 0–9 removed. Maricopa: `50385011` |

- Joins and cache keys use `apn_normalized`. Display uses `apn_raw`.
- Every API parameter that takes an APN accepts any formatting and normalizes it.
- Each region file declares a pattern for normalized APNs. An input that fails it is rejected with HTTP 422.
- Maricopa APNs are book (3 digits), map (2 digits), item (3 digits), and an optional split letter: `503-85-011`, `101-09-018A`.

Parcel lineage and town-assessed states are not handled. See [Deferred](#deferred).

## Coordinate reference systems

| Purpose | CRS |
| --- | --- |
| Transport, storage, API responses | `OGC:CRS84` |
| Area, distance, overlap, buffer | The region's `measurement_crs`. Maricopa: EPSG:26949 (NAD83 / Arizona Central, metres) |
| Maricopa parcels as the service stores them | EPSG:3857 (the service reports wkid 102100). The adapter requests CRS84 with `f=geojson` |
| Maricopa bulk downloads (planned adapter) | Read from the file's `.prj`. Arizona Central State Plane in feet is EPSG:2223. Its foot is the international foot (0.3048 m), not the US survey foot |

- Transform with `pyproj.Transformer.from_crs("OGC:CRS84", region.measurement_crs, always_xy=True)`.
- NAD83 and WGS 84 differ by 1–2 m in Arizona. Datum transformations are left to each server's defaults and to PROJ's, including PROJ's ballpark transformation when a grid file is missing.
- Check value: the demo parcel measures 640.48 acres in EPSG:26949 and 640.51 acres geodesically.

## The Parcel object

Produced by a parcel source adapter. Every adapter produces this shape regardless of what its upstream looks like.

| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| `county_fips` | string | yes | From the region file, not the upstream |
| `apn_normalized` | string | yes | See [Parcel identity](#parcel-identity) |
| `apn_raw` | string | yes | As the source displays it |
| `geometry` | GeoJSON Polygon or MultiPolygon | yes | CRS84, 2D. Adapters drop Z and M |
| `computed_acres` | float | yes | Planar area of `geometry` in the region's measurement CRS |
| `assessor_acres` | float or null | no | The source's own acreage figure. A tax-roll number, not a deed or survey |
| `owner_name_raw` | string or null | no | Unmodified. Null when the source has none |
| `owner_name_normalized` | string or null | no | `normalize_owner(owner_name_raw)`. Null when the owner is blank or redacted |
| `owner_norm_version` | string | yes | The `normalize_owner` version that produced the field above, e.g. `owner-norm@1` |
| `owner_redacted` | bool | yes | True when the source marks the owner as withheld |
| `mail_address` | MailAddress or null | no | See below |
| `jurisdiction` | string or null | no | Incorporated city or town, or `<COUNTY NAME> COUNTY (UNINCORPORATED)` |
| `zoning` | string or null | no | The source's zoning string, uninterpreted. Placeholder text maps to null |
| `plss` | string or null | no | Section, township and range as the source writes it. Maricopa: `9 4N 5W` |
| `last_sale_date` | date or null | no | |
| `last_sale_price` | int or null | no | The deed's total consideration. One deed may cover many parcels |
| `last_sale_deed_id` | string or null | no | Recording number of the deed that carried the last sale |
| `source_name` | string | yes | `name@version` of the adapter |
| `source_fetched_at` | datetime | yes | |

### MailAddress

| Field | Type |
| --- | --- |
| `line1` | string or null |
| `line2` | string or null |
| `city` | string or null |
| `state` | string or null |
| `postal_code` | string or null |
| `country` | string or null |
| `care_of` | string or null |

Internal whitespace is collapsed. Nothing else is changed. Addresses are not standardized or geocoded.

### Rules

- `assessor_acres` and `computed_acres` are both reported and never reconciled.
- When they differ by more than 2% of `assessor_acres`, the `ownership` answer carries a caveat.
- Blank and redacted owners never enter owner matching, and are never filled in from another source.

## Owner name normalization

`normalize_owner()` is one shared engine function. Adapters call it and never implement their own.

It is deterministic and versioned. The current version is `owner-norm@1`. Every Parcel records the version that produced its `owner_name_normalized`.

**Steps in `owner-norm@1`.**

1. Uppercase. Replace `&` with ` AND `.
2. Collapse internal whitespace. Strip leading and trailing whitespace and punctuation.
3. Normalize these whole tokens and phrases:

   | From | To |
   | --- | --- |
   | `L.L.C.`, `L L C` | `LLC` |
   | `LIMITED PARTNERSHIP`, `L.P.` | `LP` |
   | `INCORPORATED` | `INC` |
   | `CORPORATION` | `CORP` |
   | `COMPANY` | `CO` |
   | `ET AL` | `ETAL` |

4. Strip a leading `THE`.
5. Do not reorder names. Do not merge trustee variants: `SMITH JOHN TR` and `SMITH JOHN` stay separate.

**Match key.** The normalized name with these role tokens removed: `TR`, `TRS`, `TRUSTEE`, `TRUSTEES`, `ETAL`, `ETUX`, `EST`. The match key is used only to find candidates and to build the upstream owner search.

**Rollup.** `owner_portfolio` partitions the parcels that `get_by_owner` returns:

| List | Rule |
| --- | --- |
| `matched` | `owner_name_normalized` equals the subject's |
| `candidates` | Not matched, and either the match keys are equal or the normalized names are within `candidate_max_edit_distance` (Levenshtein) of each other |

Only `matched` parcels count toward any total or block. `candidates` are listed separately and never summed.

## Parcel source port

```python
BBox = tuple[float, float, float, float]   # (min_lon, min_lat, max_lon, max_lat), CRS84

@dataclass(frozen=True)
class Page:
    parcels: list[Parcel]
    truncated: bool                         # True when more matched than were returned

class SourceUnavailable(Exception): ...

class ParcelSource(Protocol):
    name: str                               # registry key, e.g. "maricopa"
    version: str                            # changes when the field mapping changes
    coverage: frozenset[str]                # county FIPS codes this adapter answers for

    async def get_by_id(self, county_fips: str, apn_normalized: str) -> Parcel | None: ...
    async def get_by_point(self, lon: float, lat: float) -> list[Parcel]: ...
    async def get_by_bbox(self, bbox: BBox, limit: int) -> Page: ...
    async def get_by_owner(self, county_fips: str, owner_query: str, limit: int) -> Page: ...
    async def get_by_deed(self, county_fips: str, deed_id: str) -> Page: ...
```

| Situation | Behavior |
| --- | --- |
| Nothing found | `get_by_id` returns `None`. The other methods return an empty result |
| County or point outside `coverage` | Same as nothing found |
| Upstream error, timeout, or 429/5xx after retries | Raise `SourceUnavailable` |
| More results than `limit` | Return `limit` parcels with `truncated=True` |

- `get_by_point` returns every parcel that contains the point. Stacked parcels exist (Maricopa's `FLOOR` field).
- `get_by_owner` favors recall. It returns every parcel whose raw owner name could match `owner_query`, and may over-return. The engine classifies the results. See [Owner name normalization](#owner-name-normalization).
- `get_by_deed` returns every parcel in the county whose `last_sale_deed_id` equals `deed_id`. An adapter whose source has no deed ids returns an empty result.

**Routing.** The engine holds one adapter per county, taken from the region files. Id, owner and deed lookups go to that county's adapter. Point and bbox lookups go to every loaded adapter, and the results are merged. The demo loads one.

| Adapter | Status | Coverage | Upstream |
| --- | --- | --- | --- |
| `maricopa` | implemented | `04013` | Maricopa County Assessor, ArcGIS REST, `MaricopaDynamicQueryService` layer 3 |
| `regrid` | stub | Counties in the license | Regrid parcel data (licensed, national) |
| `maricopa_bulk` | planned | `04013` | The Assessor's free Parcel Spatial Files and Secured Master downloads |

## Adapter: `maricopa`

Upstream: `https://gis.mcassessor.maricopa.gov/arcgis/rest/services/MaricopaDynamicQueryService/MapServer/3`, layer "Parcels". It stores geometry in EPSG:3857 and returns at most 1,000 features per request (`maxRecordCount`).

Requests follow [ArcGIS REST conventions](#arcgis-rest-conventions). `outFields` lists exactly the fields in the mapping table.

| Method | Query |
| --- | --- |
| `get_by_id` | `where=APN='<apn_normalized>'` |
| `get_by_point` | `geometry=<lon>,<lat>`, `geometryType=esriGeometryPoint` |
| `get_by_bbox` | `geometry=<min_lon>,<min_lat>,<max_lon>,<max_lat>`, `geometryType=esriGeometryEnvelope` |
| `get_by_owner` | `where=OWNER_NAME LIKE '<prefix>%'`, where `<prefix>` is the first two tokens of the query's match key (or its only token) |
| `get_by_deed` | `where=DEED_NUMBER='<deed_id>'` |

Single quotes inside values are doubled.

### Field mapping

| Parcel field | Maricopa field | Rule |
| --- | --- | --- |
| `county_fips` | none | `04013` |
| `apn_raw` | `APN_DASH` | As given: `503-85-011` |
| `apn_normalized` | `APN` | As given: `50385011`. Must equal the normalization of `APN_DASH`. A record where it doesn't is logged and skipped |
| `geometry` | shape | From `f=geojson` |
| `assessor_acres` | `LAND_SIZE` | Square feet ÷ 43,560. Null when 0 or null |
| `owner_name_raw` | `OWNER_NAME` | Null when blank |
| `owner_redacted` | `OWNER_NAME` | True when it contains `REDACTED` |
| `mail_address.line1` | `MAIL_ADDR1` | |
| `mail_address.line2` | `MAIL_ADDR2` | |
| `mail_address.city` | `MAIL_CITY` | |
| `mail_address.state` | `MAIL_STATE` | |
| `mail_address.postal_code` | `MAIL_ZIP` | |
| `mail_address.country` | `MAIL_CNTRY` | |
| `mail_address.care_of` | `INCAREOF` | |
| `jurisdiction` | `JURISDICTION` | `NO CITY/TOWN` becomes `MARICOPA COUNTY (UNINCORPORATED)` |
| `zoning` | `CITY_ZONING` | `CONTACT LOCAL JURISDICTION` and blank become null |
| `plss` | `STR` | As given |
| `last_sale_date` | `SALE_DATE` | Text `MM/DD/YYYY` → date. Unparseable → null |
| `last_sale_price` | `SALE_PRICE` | Text of digits → int. `0`, blank or unparseable → null |
| `last_sale_deed_id` | `DEED_NUMBER` | As given |

**Fields never used.**

| Field | What it holds |
| --- | --- |
| `Shape_Area`, `Shape_Length` | Web Mercator measurements. `Shape_Area` for the 640-acre demo parcel is 927.9 acres' worth of square metres |
| `DEED_DATE` | The recording date, not the sale date |
| `FCV_*`, `LPV_*` | Assessed values, stored as space-padded text with commas |

### Fixture checks

Observed on the live service on 2026-09-29. Recorded fixtures should reproduce them.

| Check | Expected |
| --- | --- |
| Demo parcel `503-85-011` | `LAND_SIZE` 27,878,400 (640.00 acres). Owner `DOUGLAS RANCH LAND COMPANY LLC`. `JURISDICTION` `BUCKEYE`. `STR` `9 4N 5W` |
| Its last sale | `SALE_DATE` `06/01/2022`, `SALE_PRICE` `50000000`, `DEED_NUMBER` `20220509878` |
| Parcels on deed `20220509878` | 61, totaling 33,445.6 assessor acres |
| `OWNER_NAME LIKE 'DOUGLAS RANCH%'` | 62 parcels |
| Parcels with a blank owner | 3,746 |
| Owners containing `REDACTED` | 1 |
| Distinct `JURISDICTION` values | 26 cities and towns, `NO CITY/TOWN`, and null |
| Split-letter APN | `101-09-018A` normalizes to `10109018A` |

## Adapter: `regrid` (stub)

Not implemented. The class exists, reads `coverage` from its config, and raises `NotImplementedError` from every method.

Mapping from Regrid's published schema, for when it is built:

| Parcel field | Regrid field |
| --- | --- |
| `county_fips` | `geoid` (state + county FIPS) |
| `apn_raw` | `parcelnumb` |
| `apn_normalized` | Engine normalization of `parcelnumb`. Regrid's `parcelnumb_no_formatting` removes non-alphanumerics the same way and must agree |
| `assessor_acres` | `gisacre` (acreage provided by the source). `deeded_acres` when `gisacre` is null |
| `owner_name_raw` | `unmodified_owner` when present, else `owner`. Regrid standardizes `owner` |
| `mail_address.line1` | `mailadd` |
| `mail_address.line2` | `mail_address2` |
| `mail_address.city` | `mail_city` |
| `mail_address.state` | `mail_state2` |
| `mail_address.postal_code` | `mail_zip` |
| `mail_address.country` | `mail_country` |
| `mail_address.care_of` | `careof` |
| `zoning` | `zoning` |
| `last_sale_date` | `saledate` |
| `last_sale_price` | `saleprice` |
| `last_sale_deed_id` | None. Always null |
| `jurisdiction` | None. Always null |
| `plss` | None. Always null (Regrid carries PLSS only inside the free-text `legaldesc`) |

- `ll_uuid` is Regrid's parcel ID that stays stable across county refreshes. No Parcel field holds it until lineage is built.
- `ll_gisacre` is Regrid's own computed area. The engine computes `computed_acres` itself and ignores it.
- With no deed ids, `comps` cannot group multi-parcel sales. It says so in a caveat.

## The LayerAnswer record

Every layer returns this and nothing else.

```json
{
  "layer": "slope",
  "parcel_id": ["04013", "50385011"],
  "question": "Is the grade buildable?",
  "value": 2.3,
  "units": "percent",
  "statistic": "mean",
  "verdict": "pass",
  "threshold_set": "solar-utility-scale@0.4.0",
  "rule": "mean_slope_pct 2.3 <= pass_max_pct 5",
  "source": "USGS 3D Elevation Program (3DEP) bare-earth DEM",
  "source_date": null,
  "fetched_at": "2026-09-30T19:04:11Z",
  "resolution_m": 10,
  "positional_error_m": null,
  "positional_error_basis": null,
  "method": "zonal histogram of slope over the parcel buffered inward 10 m; bins converted from degrees to percent",
  "caveats": [],
  "detail": { "max_slope_pct": 11.4, "fraction_over_pass_max": 0.031, "fraction_over_flag_max": 0.004 }
}
```

(The values in this example are illustrative.)

| Field | Type | Notes |
| --- | --- | --- |
| `layer` | string | Registry key. Stable, machine-facing |
| `parcel_id` | `[county_fips, apn_normalized]` | The parcel this answer is about |
| `question` | string | Plain-English question. Default export header |
| `value` | number, string, bool, or null | Null only when `verdict` is `unknown`, `unavailable`, `not_evaluated` or `not_applicable` |
| `units` | enum or null | From the units list below. Present whenever `value` is numeric |
| `statistic` | enum | `mean`, `median`, `min`, `max`, `sum`, `fraction`, `count`, `categorical`, `boolean` |
| `verdict` | enum | See [Verdicts](#verdicts) |
| `threshold_set` | string or null | `name@version` of the threshold file. Null when no threshold applied |
| `rule` | string or null | The comparison that decided the verdict, rendered as text. Not executable. Format in [Threshold file format](#threshold-file-format) |
| `source` | string | Dataset name as its publisher names it |
| `source_date` | date or null | When the publisher last updated the data. Null when the publisher states none. Never filled with `fetched_at` |
| `fetched_at` | datetime | When we pulled it |
| `resolution_m` | number or null | Raster cell size. Null for vector sources |
| `positional_error_m` | number or null | The horizontal error figure this answer used. Null when the layer makes no geometric comparison |
| `positional_error_basis` | enum or null | `published`, `map_scale` or `assumed`. Null when `positional_error_m` is null |
| `method` | string | How `value` was derived from `source` |
| `caveats` | list of string | Machine-generated flags |
| `detail` | object | See [Detail keys](#detail-keys) |

### Units

| Unit | Used for |
| --- | --- |
| `percent` | Slope |
| `fraction` | Shares from 0 to 1 |
| `m` | Distance, length |
| `acres` | Area |
| `usd` | Money |
| `usd_per_acre` | Price per area |
| `count` | Counts |

Categorical and boolean values have `units: null`.

### Positional error basis

| Basis | Meaning |
| --- | --- |
| `published` | The publisher states a horizontal accuracy for the dataset |
| `map_scale` | Derived from the source's compilation scale under the National Map Accuracy Standards: 1/50 inch at map scale, for scales smaller than 1:20,000. 1:24,000 gives 12.2 m |
| `assumed` | No published figure exists. The value comes from the layer registry and is a guess |

### Detail keys

`detail` has two tiers.

1. **Documented keys.** Each layer lists the keys it guarantees in the [Layer registry](#layer-registry). They are contract. Projections may read them. Removing or renaming one changes the layer's `version`.
2. **Extras.** Any other key. Free-form. No consumer may require one.

## Verdicts

| Verdict | Meaning |
| --- | --- |
| `pass` | Measured, inside the threshold |
| `flag` | Measured, and near the threshold, partially violating it, or uncertain within positional error |
| `fail` | Measured, outside the threshold |
| `info` | Answered. No threshold applies |
| `unknown` | The source was queried successfully and has no coverage or no determination here |
| `unavailable` | The source errored, timed out, or rate-limited |
| `not_evaluated` | No source is wired for this layer in this build or region |
| `not_applicable` | The question is meaningless for this parcel |

- `worst_verdict` ranks `fail` over `flag` over `pass` and ignores the other five. It is null when no answer is `pass`, `flag` or `fail`.
- A layer never raises on upstream failure. It catches the error and returns `unavailable`, with the error class in `caveats`.

## Positional uncertainty: the ε band

Every answer that compares geometry against a threshold is evaluated at three positions: as mapped, and with the constraint moved by ε in each direction. (An ε band, also called a Perkal band, is a strip of width ε on each side of a boundary.)

```
ε = sqrt(parcel_positional_error_m² + constraint_positional_error_m²)
```

- `parcel_positional_error_m` comes from the region file.
- The constraint's error comes from the layer registry. The answer reports it as `positional_error_m`, with its basis.
- The constraint features are buffered. The parcel is not.
- All of it is computed in the region's measurement CRS.

**Rule.** When the verdicts at the two bounds differ, the verdict is `flag`, `boundary_uncertain` is true, and `caveats` gains one line naming the layer and ε.

### Overlap keys

Documented `detail` keys on every overlap answer.

| Key | Type | Meaning |
| --- | --- | --- |
| `overlap_fraction` | float | Overlapping area ÷ parcel area, constraint as mapped |
| `overlap_fraction_min` | float | Same, constraint buffered inward by ε |
| `overlap_fraction_max` | float | Same, constraint buffered outward by ε |
| `overlap_acres` | float | Overlapping area, constraint as mapped |
| `epsilon_m` | float | ε |
| `boundary_uncertain` | bool | The verdicts at `overlap_fraction_min` and `overlap_fraction_max` differ |

### Distance keys

Documented `detail` keys on every distance answer.

| Key | Type | Meaning |
| --- | --- | --- |
| `distance_m` | float | Parcel boundary to the nearest qualifying feature. 0 when they intersect |
| `distance_min_m` | float | `max(0, distance_m − ε)` |
| `distance_max_m` | float | `distance_m + ε` |
| `epsilon_m` | float | ε |
| `boundary_uncertain` | bool | The verdicts at `distance_min_m` and `distance_max_m` differ |

Example: a flood answer where 3% of the parcel overlaps the Special Flood Hazard Area.

```json
"detail": {
  "overlap_fraction": 0.03,
  "overlap_fraction_min": 0.0,
  "overlap_fraction_max": 0.081,
  "overlap_acres": 1.2,
  "epsilon_m": 30.4,
  "boundary_uncertain": true,
  "zones": ["A", "X"],
  "floodway_fraction": 0.0,
  "undetermined_fraction": 0.0
}
```

Pass at the lower bound, fail at the upper: the verdict is `flag`.

## Layer kinds

| Kind | Reads | Computes | Layers |
| --- | --- | --- | --- |
| `parcel` | The parcel port | Facts about the parcel, its owner and nearby sales | `ownership`, `owner_portfolio`, `comps` |
| `overlap` | Polygon features from an ArcGIS feature layer | Overlap fractions per category, with the ε band | `flood`, `wetlands`, `land_status` |
| `proximity` | Line features from an ArcGIS feature layer or a local file | Distance to the nearest qualifying feature and length inside the parcel, with the ε band | `hydrology`, `transmission` |
| `raster` | An ArcGIS ImageServer | Zonal statistics over the parcel | `slope` |
| `stub` | Nothing | A `not_evaluated` answer that names what is missing | `species`, `permits` |

`overlap`, `proximity`, `raster` and `stub` each have one implementation. A layer of those kinds is a short module that sets the kind's parameters:

| Kind | Parameters |
| --- | --- |
| `overlap` | Service URL and layer id, `outFields`, a category function (feature → category or null), constraint error and basis |
| `proximity` | Service URL and layer id, or file path; `outFields`; a class function; a qualifying predicate; constraint error and basis |
| `raster` | ImageServer URL, raster function, cell size, value conversion |
| `stub` | The planned source, as text |

Each `parcel` layer is its own module.

## Layer protocol

```python
class Layer(Protocol):
    key: str
    kind: Literal["parcel", "overlap", "proximity", "raster", "stub"]
    question: str
    version: str
    freshness_class: Literal["volatile", "slow", "static", "frozen"] | None   # None for stubs

    async def answer(self, parcel: Parcel, ctx: LayerContext) -> LayerAnswer: ...

@dataclass(frozen=True)
class LayerContext:
    thresholds: ThresholdSet
    region: Region
    parcels: ParcelSource        # the adapter for parcel.county_fips
    http: httpx.AsyncClient
    now: datetime                # injected, for lookbacks and tests
```

## Layer registry

| `layer` | Kind | Demo | Question | Source | Positional error | Freshness |
| --- | --- | --- | --- | --- | --- | --- |
| `ownership` | parcel | live | Who owns it, and where do we mail them? | Parcel port | none | `volatile` |
| `owner_portfolio` | parcel | live | What else does the owner hold, and how much of it is one block? | Parcel port | none | `volatile` |
| `comps` | parcel | live | What has nearby land sold for, per acre? | Parcel port | none | `volatile` |
| `slope` | raster | live | Is the grade buildable? | USGS 3DEP bare-earth DEM | none (10 m cells) | `static` |
| `flood` | overlap | live | Is it in a FEMA flood hazard area? | FEMA National Flood Hazard Layer | 30 m, `assumed` | `slow` |
| `wetlands` | overlap | live | Are there mapped wetlands? | USFWS National Wetlands Inventory | 12.2 m, `map_scale` | `slow` |
| `land_status` | overlap | live | Who manages the surface? | BLM Surface Management Agency | 30 m, `assumed` | `slow` |
| `hydrology` | proximity | live | Do streams or canals cross it? | USGS National Hydrography Dataset | 12.2 m, `map_scale` | `static` |
| `transmission` | proximity | live, from a file | How far to the nearest qualifying transmission line? | HIFLD Open transmission lines, archived snapshot | 50 m, `assumed` | `frozen` |
| `species` | stub | `not_evaluated` | Any listed-species risk? | USFWS IPaC (planned) | none | none |
| `permits` | stub | `not_evaluated` | What permits are required? | None | none | none |

Each threshold key named below is defined in [Threshold file format](#threshold-file-format).

### `ownership`

- **Value.** `owner_name_raw`. Null when the owner is blank or redacted. Statistic `categorical`.
- **Verdict.** `info`. `unknown` when the owner is blank or redacted.
- **Caveats.** Owner redacted at the source. Assessor and computed acres differ by more than 2%.
- **Documented keys.** `owner_redacted` (bool), `acreage_gap_fraction` (float or null: the acreage difference ÷ `assessor_acres`).

### `owner_portfolio`

- **Reads.** `ctx.parcels.get_by_owner(county_fips, owner_name_raw, limit=2000)`, then the partition in [Owner name normalization](#owner-name-normalization). A truncated result adds a caveat.
- **Blocks.** Two matched parcels are in the same block when their polygons touch or lie within `contiguity_gap_m` of each other. Blocks are connected components.
- **Value.** Acres of the block that contains the subject parcel: the sum of `computed_acres`. Statistic `sum`, units `acres`.
- **Verdict.** `pass` when the value is at least `pass_min_block_acres`, otherwise `flag`. `unknown` when the owner is blank or redacted.
- **Documented keys.** `matched_count`, `matched_acres`, `matched_apns` (list of `apn_raw`), `block_parcel_count`, `block_count`, `largest_block_acres`, `candidates` (list of `{apn_raw, owner_name_raw, computed_acres}`), `truncated`.

### `comps`

- **Reads.** `ctx.parcels.get_by_bbox` over the bbox that contains the radius (`limit=5000`), then `ctx.parcels.get_by_deed` once per qualifying deed. A truncated result adds a caveat.
- **Steps.**
  1. Candidates are parcels whose centroid lies within `radius_km` of the subject's centroid, measured in the region's measurement CRS.
  2. Keep candidates whose `last_sale_date` falls within `lookback_years` of `ctx.now` and whose `last_sale_price` is at least `min_price_usd`.
  3. Group them by `last_sale_deed_id`. A parcel with no deed id is its own group.
  4. A group's acres are the sum of `assessor_acres` over every parcel on the deed in the county, from `get_by_deed`, including parcels outside the radius. Its price is the deed's `last_sale_price`. When parcels on one deed disagree on price, use the most common value and add a caveat.
  5. Drop groups smaller than `min_group_acres`.
  6. Each group's price per acre is its price ÷ its acres.
  7. The subject's own last sale, grouped the same way, is reported as `subject_sale` whether or not it falls in the lookback. Its deed is left out of the median.
- **Value.** The median price per acre across the remaining groups. Statistic `median`, units `usd_per_acre`.
- **Verdict.** `info`. `unknown` when no group remains, or when the region sets `sale_prices_public: false` (then the source is not queried).
- **Caveats.** Always: `Sale prices are each deed's total consideration, divided over the deed's total assessor acres.` When groups lack a deed id: the count. When a deed's parcels lack acreage: the deed.
- **Documented keys.** `sale_count`, `sales` (list of `{deed_id, sale_date, price_usd, parcel_count, acres, usd_per_acre}`), `subject_sale` (same shape, or null), `radius_km`, `lookback_years`, `truncated`.

Check value: the demo parcel's `subject_sale` is deed `20220509878`, 61 parcels, 33,445.6 acres, $50,000,000, $1,495 per acre.

### `slope`

- **Reads.** The USGS 3DEP bare-earth elevation ImageServer, through a slope raster function, as a server-side histogram over the parcel buffered inward 10 m. When the inward buffer is empty, the whole parcel is used and a caveat says so.
- **Conversion.** The service returns slope in degrees. Each histogram bin is converted to percent (100 × tan θ) before any statistic is computed.
- **Value.** Mean slope in percent. Statistic `mean`.
- **Verdict.** `pass` at or below `pass_max_pct`, `flag` at or below `flag_max_pct`, otherwise `fail`. No ε band.
- **Documented keys.** `max_slope_pct`, `fraction_over_pass_max`, `fraction_over_flag_max`.

### `flood`

- **Reads.** FEMA's National Flood Hazard Layer, flood hazard zones (`S_FLD_HAZ_AR`). Fields: `FLD_ZONE`, `ZONE_SUBTY`, `SFHA_TF`.
- **Constraint.** Polygons with `SFHA_TF = 'T'`. That is FEMA's Special Flood Hazard Area: the 1%-annual-chance zones (A, AE, AH, AO, AR, A99, V, VE and their numbered variants, per 44 CFR 59.1).
- **Value.** `overlap_fraction` of the Special Flood Hazard Area. Statistic `fraction`.
- **Verdict.** `pass` at 0, `flag` above 0 up to `flag_max_fraction`, `fail` above it. The ε band applies. `unknown` when no NFHL polygon intersects the parcel, or when every intersecting polygon is zone `D` or `AREA NOT INCLUDED`.
- **Documented keys.** The overlap keys, `zones` (distinct `FLD_ZONE` values present), `floodway_fraction` (share inside polygons whose `ZONE_SUBTY` contains `FLOODWAY`), `undetermined_fraction` (share in zone `D` or `AREA NOT INCLUDED`).

### `wetlands`

- **Reads.** USFWS National Wetlands Inventory polygons. Fields: `ATTRIBUTE` (Cowardin code), `WETLAND_TYPE`.
- **Value.** `overlap_fraction` of any wetland polygon. Statistic `fraction`.
- **Verdict.** `pass` at 0, `flag` above 0 up to `flag_max_fraction`, `fail` above it. The ε band applies.
- **Caveats.** Always: `NWI polygons are photo-interpreted. They are not a jurisdictional delineation.`
- **Documented keys.** The overlap keys, `types` (distinct `WETLAND_TYPE` values present).

### `land_status`

- **Reads.** BLM National Surface Management Agency (SMA) polygons.
- **Categories.**

  | Category | SMA codes |
  | --- | --- |
  | `BLM` | `BLM` |
  | `TRIBAL` | `BIA` |
  | `BOR` | `BOR` |
  | `FWS` | `FWS` |
  | `NPS` | `NPS` |
  | `FS` | `FS` |
  | `DOD` | `AF`, `ARMY`, `NAVY`, `MC` |
  | `OTHER_FEDERAL` | Any other federal agency code |
  | `STATE` | `ST` |
  | `LOCAL` | `LG` |
  | `PRIVATE_OR_UNKNOWN` | `PVT`, `UND`, or no SMA polygon |

- **Value.** The category with the largest share. Statistic `categorical`.
- **Verdict.** `fail` when any category in `fail_categories` has a share above `min_fraction`. Otherwise `flag` when any category in `flag_categories` does. Otherwise `pass`. The ε band applies to each listed category's share.
- **Caveats.** Always: `SMA is not a legal land-status record. Surface only; mineral estate not assessed.`
- **Documented keys.** `category_fractions` (category → share), `doi_fraction` (sum of `BLM`, `TRIBAL`, `BOR`, `FWS` and `NPS`), `epsilon_m`, `boundary_uncertain`.

### `hydrology`

- **Reads.** USGS National Hydrography Dataset, high-resolution flowlines. Field: `FCode`.
- **Classes.**

  | Class | FCode |
  | --- | --- |
  | `perennial` | 46006 |
  | `intermittent` | 46003 |
  | `ephemeral` | 46007 |
  | `stream_unclassified` | 46000 |
  | `canal` | 336xx |
  | `artificial_path` | 55800 |
  | `other` | Anything else |

- **Value.** Distance from the parcel to the nearest flowline in `flag_classes`. 0 when one crosses. Statistic `min`, units `m`.
- **Verdict.** `flag` at 0, otherwise `pass`. The ε band applies: a qualifying flowline within ε of the boundary flags.
- **Caveats.** Always: `NHD was retired on 2023-10-01 and is no longer maintained.`
- **Documented keys.** The distance keys, `length_m_by_class` (class → metres inside the parcel).

### `transmission`

- **Reads.** A pinned local snapshot of HIFLD Open's Electric Power Transmission Lines. HIFLD Open shut down on 2025-08-26, and public archives hold its last release. Fields: `VOLTAGE` (kV), `VOLT_CLASS`, `OWNER`, `STATUS`, `SOURCEDATE`, `SUB_1`, `SUB_2`.
- **Qualifying.** `VOLTAGE` at least `min_voltage_kv`. A line with a missing or non-positive `VOLTAGE` never qualifies.
- **Value.** Distance to the nearest qualifying line. Statistic `min`, units `m`.
- **Verdict.** `pass` at or below `pass_max_m`, `flag` at or below `flag_max_m`, otherwise `fail`. The ε band applies.
- **`source_date`.** The latest `SOURCEDATE` in the snapshot.
- **Caveats.** Always: `Pinned snapshot of a discontinued dataset. Substations not evaluated.`
- **Documented keys.** The distance keys, `line_voltage_kv`, `line_owner`, `line_substations` (`[SUB_1, SUB_2]` as given), `nearest_any_voltage_m`.

### `species`

- **Verdict.** `not_evaluated`. Value null.
- **Documented keys.** `planned_source`: `USFWS IPaC Location API. POST /location/api/resources with a GeoJSON polygon. Synchronous. Returns listed species by range, and critical habitat. An API key will be required.`

### `permits`

- **Verdict.** `not_evaluated`. Value null.
- **Caveats.** `No queryable permit source. Permitting authority: <jurisdiction>.`
- **Documented keys.** `jurisdiction` (from the Parcel), `planned_source` (null).

### Freshness classes

| Class | Layers | Cache TTL |
| --- | --- | --- |
| `volatile` | `ownership`, `owner_portfolio`, `comps` | 24 hours |
| `slow` | `flood`, `wetlands`, `land_status` | 30 days |
| `static` | `slope`, `hydrology` | Until the layer's or the source's version changes |
| `frozen` | `transmission` | Pinned snapshot. `source_date` shown in the UI |

Stub answers are not cached.

## Source terms

Each region file carries the terms of its parcel source.

| `commercial_use` | Meaning |
| --- | --- |
| `permitted` | The source's terms allow commercial use |
| `prohibited` | They don't |
| `unconfirmed` | Not yet established. Treated as `prohibited` |

**Export rule.** Projection columns marked `contact: true` (owner name, mailing address) are filled only when the parcel's region has `commercial_use: permitted`. Otherwise their cells are blank and the Flags column says `Owner contact withheld: <region id> terms <commercial_use>`. The dossier and the viewer show everything.

**Maricopa.**

- The Assessor publishes its datasets free of charge. Formal public-records requests use a Non-Commercial Purpose or Commercial Purpose request form.
- The Assessor's Data Sharing page says shared data may not be used or distributed for commercial gain or profit.
- A.R.S. 39-121.03 counts use with anticipated direct or indirect monetary gain as a commercial purpose.
- An inquiry is open with the Assessor on whether this prototype needs a Commercial Purpose request (form FOR-025). Until it resolves, `commercial_use` is `unconfirmed`.

**Federal layers.** NFHL, NWI, SMA, NHD, 3DEP and the HIFLD transmission snapshot are federal public data.

## The Dossier object

```json
{
  "parcels": [ { "...Parcel..." } ],
  "answers": [ { "...LayerAnswer..." } ],
  "threshold_set": "solar-utility-scale@0.4.0",
  "worst_verdict": "flag",
  "verdict_counts": {
    "pass": 5, "flag": 2, "fail": 0, "info": 2,
    "unknown": 0, "unavailable": 0, "not_evaluated": 2, "not_applicable": 0
  },
  "cached_layers": ["slope", "flood", "hydrology"],
  "aggregate": null,
  "assembled_at": "2026-09-30T19:04:12Z"
}
```

- `parcels` is a list. N=1 is the common case.
- `answers` holds one answer per layer per parcel. Each names its parcel in `parcel_id`.
- `verdict_counts` always lists all eight verdicts.
- `worst_verdict` is never displayed without `verdict_counts` beside it.
- `cached_layers` lists the layers whose answers came from the cache.
- `aggregate` is null for N=1. For N>1 it is the object below. It is defined now and returned as null by the demo build.

| `aggregate` field | Type | Meaning |
| --- | --- | --- |
| `total_assessor_acres` | float or null | Sum over parcels. Null if any parcel lacks it |
| `total_computed_acres` | float | Sum over parcels |
| `distinct_owners` | int | Distinct non-null `owner_name_normalized` values |
| `worst_verdict_by_layer` | object | Layer key → worst of `pass`, `flag`, `fail` across parcels, or null |

## Cache

```
key = (layer, layer_version, parcel_id, geometry_hash, parcel_source, threshold_digest)
```

| Part | Definition |
| --- | --- |
| `layer_version` | `Layer.version` |
| `geometry_hash` | First 16 hex characters of SHA-256 over the WKB of the parcel geometry, after dropping Z and M, `shapely.set_precision(geometry, 1e-7)`, then `shapely.normalize` |
| `parcel_source` | `ParcelSource.name@version` |
| `threshold_digest` | First 12 hex characters of SHA-256 over the threshold file's bytes |

- A served record keeps its original `fetched_at`.
- TTL is set per freshness class.
- An edit to a threshold file without a version bump still changes `threshold_digest`.

## ArcGIS REST conventions

These apply to the `maricopa` adapter and to every `overlap` and `proximity` layer that reads an ArcGIS feature layer.

| Parameter | Value |
| --- | --- |
| `f` | `geojson`. The response is CRS84 longitude/latitude with no `crs` member |
| `outFields` | An explicit list. Never `*` |
| `returnGeometry` | `true` only when the geometry is used |
| `returnZ`, `returnM` | `false` |
| `inSR` | `4326` on any geometry filter. Esri geometry puts longitude in x |
| `spatialRel` | `esriSpatialRelIntersects` |
| `orderByFields` | The layer's object-id field, whenever paging |
| `resultRecordCount` | The layer's `maxRecordCount`, read from the layer's metadata at startup |
| `resultOffset` | Advanced by the number of features received |

- Paging stops when a page returns fewer features than requested and carries no `exceededTransferLimit: true`.
- A 200 response whose body contains an `error` member is a failure.
- Retry 429 and 5xx up to 3 times, with backoff of 0.5, 1 and 2 seconds, honoring `Retry-After`. Then fail (`SourceUnavailable` in an adapter, `unavailable` in a layer).
- At most 4 concurrent requests per host.
- Send a `User-Agent` naming the project and a contact address, both set in config.

## Region file format

`config/regions/<id>.yaml`

```yaml
id: maricopa-az
name: Maricopa County, Arizona
counties: ["04013"]
parcel_source: maricopa
measurement_crs: EPSG:26949
apn_pattern: '^[0-9]{8}[A-Z]?$'      # applied to normalized APNs
parcel_positional_error_m: 5
parcel_positional_error_basis: assumed
sale_prices_public: true
terms:
  commercial_use: unconfirmed         # permitted, prohibited, or unconfirmed
  basis: >-
    Assessor Data Sharing page; A.R.S. 39-121.03.
    Commercial Purpose request (FOR-025) inquiry open.
```

- A county FIPS code belongs to at most one region.
- `parcel_source` names an adapter whose `coverage` includes every listed county.
- `sale_prices_public: false` makes `comps` return `unknown` without querying. Use it for non-disclosure states.
- `parcel_positional_error_m` enters ε for every overlap and distance answer on the region's parcels.

## Threshold file format

`config/thresholds/<name>.yaml`

```yaml
name: solar-utility-scale
version: 0.4.0
technology: solar_pv
notes: Starting values. Not confirmed by anyone at Invenergy.

slope:
  pass_max_pct: 5
  flag_max_pct: 8
  confidence: guess

flood:
  flag_max_fraction: 0.02
  confidence: guess

wetlands:
  flag_max_fraction: 0.05
  confidence: guess

land_status:
  fail_categories: [NPS, DOD]
  flag_categories: [BLM, TRIBAL, BOR, FWS, FS, STATE, OTHER_FEDERAL]
  min_fraction: 0.01
  confidence: guess

hydrology:
  flag_classes: [perennial, intermittent, canal]
  confidence: guess

transmission:
  min_voltage_kv: 115
  pass_max_m: 3000
  flag_max_m: 8000
  confidence: guess

owner_portfolio:
  pass_min_block_acres: 1000
  contiguity_gap_m: 0
  candidate_max_edit_distance: 2
  confidence: guess

comps:
  radius_km: 16
  lookback_years: 5
  min_price_usd: 1000
  min_group_acres: 40
  confidence: guess
```

- Every block carries `confidence`: `guess`, `sourced` (published guidance; requires a `citation` key), or `customer` (stated by the organization using the file).
- The loader rejects missing keys and unknown keys.
- The file holds numbers and lists. The comparisons live in each layer's verdict rule in the [Layer registry](#layer-registry).
- Changing any value produces a new `version`. Cached answers keep the version that produced them.
- Threshold sets are per technology.

**`rule` text.** Each layer renders the comparison that decided its verdict as `<metric> <value> <op> <key> <threshold>`, for example `mean_slope_pct 2.3 <= pass_max_pct 5`. When the threshold is a constant, the key is left out: `sfha_fraction 0 == 0`. Under the ε band: `<metric> [<min>, <max>] at ε <epsilon> m spans <key> <threshold>`.

| Layer | Metric name |
| --- | --- |
| `slope` | `mean_slope_pct` |
| `flood` | `sfha_fraction` |
| `wetlands` | `wetland_fraction` |
| `land_status` | `<category>_fraction` |
| `hydrology` | `flagged_flowline_distance_m` |
| `transmission` | `qualifying_line_distance_m` |
| `owner_portfolio` | `block_acres` |

## Column projection format

`config/projections/<name>.yaml`

```yaml
name: land-screening-v1
confidence: guess
columns:
  - { header: APN,              from: parcel.apn_raw }
  - { header: Owner,            from: parcel.owner_name_raw, contact: true }
  - { header: Mail address,     from: parcel.mail_address,   contact: true }
  - { header: Jurisdiction,     from: parcel.jurisdiction }
  - { header: S-T-R,            from: parcel.plss }
  - { header: Acres (assessor), from: parcel.assessor_acres }
  - { header: Acres (calc),     from: parcel.computed_acres }
  - { header: Owner block ac,   from: owner_portfolio.value }
  - { header: Owner total ac,   from: owner_portfolio.detail.matched_acres }
  - { header: Mean slope %,     from: slope.value }
  - { header: Slope,            from: slope.verdict }
  - { header: SFHA share,       from: flood.value }
  - { header: Flood zones,      from: flood.detail.zones }
  - { header: Flood,            from: flood.verdict }
  - { header: Wetlands,         from: wetlands.verdict }
  - { header: Land status,      from: land_status.value }
  - { header: Streams,          from: hydrology.verdict }
  - { header: Tx distance m,    from: transmission.value }
  - { header: Comps $/ac,       from: comps.value }
  - { header: Last sale,        from: parcel.last_sale_date }
  - { header: Last sale $/ac,   from: comps.detail.subject_sale.usd_per_acre }
  - { header: Species,          from: species.verdict }
  - { header: Permits,          from: permits.verdict }
  - { header: Flags,            from: _.caveats }
```

- `from` is a dotted path into the dossier. `parcel.*` reads the Parcel. `<layer>.*` reads that layer's LayerAnswer, including its documented `detail` keys and nothing else. `_.caveats` collects the caveats of every answer for the row's parcel.
- The loader checks every path against the Parcel model and each layer's documented keys at startup. An invalid path stops startup.
- `header` is optional. It defaults to the layer's `question` for layer paths and to the field name for parcel paths.
- `contact: true` marks columns governed by the [export rule](#source-terms).
- One row per parcel, in the order the `apn` parameters were given.

| Cell value | Rendered as |
| --- | --- |
| null | Empty |
| bool | `TRUE` or `FALSE` |
| number | As is. No thousands separators |
| date | `YYYY-MM-DD` |
| object | Non-null parts joined with `, ` |
| list | Items joined with `; ` |

This column set is unconfirmed. See [`design.md`](design.md) for how it gets corrected.

## HTTP API

| Route | Returns |
| --- | --- |
| `GET /dossier?county=04013&apn=503-85-011&thresholds=solar-utility-scale` | Dossier. `apn` repeats, up to 50, all in `county`. Any APN formatting |
| `GET /portfolio?county=04013&owner=<text>` | `{matched, candidates, blocks, truncated}`. `matched` and `candidates` are Parcel lists. `blocks` is a list of `{acres, apns}`, largest first |
| `GET /export?county=04013&apn=...&thresholds=solar-utility-scale&projection=land-screening-v1` | CSV per the projection. `text/csv; charset=utf-8`, header row first |
| `GET /parcels?bbox=<min_lon>,<min_lat>,<max_lon>,<max_lat>&limit=2000` | GeoJSON FeatureCollection. Each feature carries `county_fips`, `apn_raw` and `apn_normalized`. The collection carries a `truncated` member |

| Status | When |
| --- | --- |
| 404 | The parcel is not in its county's source |
| 422 | A malformed APN, a bbox out of order, an unknown county, threshold set or projection |
| 503 | The parcel source is unavailable. A failing layer does not cause a 503; it returns `unavailable` inside a 200 |

FastAPI generates an OpenAPI document from the routes. That document is the full route schema. This table is the summary.

## Deferred

Written down so the seams are visible. Nothing here is built.

| Item | Status |
| --- | --- |
| Parcel lineage | Counties either retire a split parent's number or keep it for one child, and both are allowed (IAAO, *Standard on Digital Cadastral Maps and Parcel Identifiers*, §7.3). No lineage table exists. The geometry hash keeps cached answers from outliving a redraw |
| Town-assessed states | In New York, New England and New Jersey, parcel numbers repeat across towns within a county. `parcel_id` would gain a third part, the county subdivision code |
| Non-disclosure states | Sale prices are not public records in Utah, New Mexico, Texas and several others. Their regions set `sale_prices_public: false` |
| Land with no assessor parcel | Every layer except `ownership`, `owner_portfolio` and `comps` needs only a geometry. A drawn-site input can reuse them |
| Related-party sales | The Assessor's free Sales Affidavits file could filter non-arm's-length sales out of comps. Not used |
| `maricopa_bulk` adapter | The Assessor's free Parcel Spatial Files and Secured Master, loaded locally. Its field mapping gets written from the file layouts when it is built |
| `species`, substations, `permits` | Stubs or omissions, as listed above |
| Datums | NATRF2022 and SPCS2022, NGS's replacements for NAD83 and State Plane, are not handled |
| Hydrology successor | USGS's 3D Hydrography Program (3DHP) replaces NHD |
| NHD waterbodies, NWI coverage gaps | Waterbody polygons are not read. Areas NWI never mapped are not reported as `unknown` |
