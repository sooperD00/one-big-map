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
| Units | Metres for every length and distance, including threshold keys. Acres are international acres: 1 acre = 4,046.8564224 m². Money is US dollars |
| Time | Dates are `YYYY-MM-DD`. Datetimes are UTC, ISO 8601, in whole seconds, ending in `Z`: `2026-09-30T19:04:11Z`. Fractional seconds are truncated on input |
| Absent values | `null`. Never `""`, never whitespace only, never `0` |
| Blank | Empty or whitespace only. Field mappings that say "blank" mean this |
| Upstream field names | Matched case-insensitively |
| `name@version` | Name: lowercase letters and digits, words joined by a single `-` or `_`. Version: letters and digits, parts joined by a single `.`, `-` or `+`. Checked when a file loads or an adapter registers |

```
^[a-z0-9]+(?:[-_][a-z0-9]+)*@[A-Za-z0-9]+(?:[.+-][A-Za-z0-9]+)*$
```

### Number formats

Applied to `rule` text and to CSV cells. JSON carries full precision.

| Unit | Format |
| --- | --- |
| `fraction` | 3 decimals |
| `percent` | 1 decimal |
| `m` | 1 decimal |
| `acres` | 1 decimal |
| `usd_per_acre` | Whole dollars |

- No format uses thousands separators.
- A number with a unit renders by its unit, integer or float: `pass_max_pct` `5` renders `5.0`, and `format_number(0, "fraction")` renders `0.000`.
- An integer with no unit renders as its digits.
- A float with no unit has no format, and rendering one raises.
- Parcel fields declare their units in the Parcel table, `value` takes its layer's `units`, and each `detail` key declares its unit in its layer's Documented keys. The projection loader looks up the unit of every exported float path at startup. A float path with no unit stops startup.
- In `rule` text, a value never renders equal to a threshold it doesn't equal. A threshold here is any threshold in the layer's verdict rule, printed or not, including a constant `0`. When a value would, every value and threshold in the string gains decimals together, one at a time, until none does. ε and constants keep their own formats. CSV cells keep the fixed formats.
- Rounding is half away from zero, on the value's shortest decimal form, the one Python's `repr` prints. `0.15` m renders as `0.2`, `2.25` percent as `2.3`, and a `usd_per_acre` of `1494.5` as `1495`.
- A value that rounds to zero renders without a minus sign: `-0.04` m is `0.0`.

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

- `apn_normalized` is the APN half of every join and cache key, never `apn_raw`. Display uses `apn_raw`.
- Every route and CLI command works in one county. An APN list in a response (the APNs in `/portfolio` blocks, `missing_apns`, `owner_portfolio`'s `matched_apns` and `candidates`) belongs to that county.
- Every API parameter that takes an APN accepts any formatting and normalizes it.
- Each region file declares a pattern for normalized APNs. An input that fails it is rejected with HTTP 422.
- Maricopa APNs are book (3 digits), map (2 digits), item (3 digits), and an optional split letter: `503-85-011`, `101-09-018A`.

Parcel lineage and town-assessed states are not handled. See [Deferred](#deferred).

## Coordinate reference systems

| Purpose | CRS |
| --- | --- |
| Transport, storage, API responses | `OGC:CRS84` |
| Area, distance, overlap, buffer, slope | The region's `measurement_crs`. Maricopa: EPSG:26949 (NAD83 / Arizona Central, metres) |
| Maricopa parcels as the service stores them | EPSG:3857 (the service reports wkid 102100; a wkid is Esri's "well-known ID" for a CRS). The adapter requests CRS84 with `f=geojson` |
| Maricopa bulk downloads (planned adapter) | Read from the file's `.prj`. Arizona Central State Plane in feet is EPSG:2223. Its foot is the international foot (0.3048 m), not the US survey foot |

- Transform with `pyproj.Transformer.from_crs("OGC:CRS84", region.measurement_crs, always_xy=True)`.
- Datum transformations between NAD83 and WGS 84 are left to each server's defaults and to PROJ's, including PROJ's ballpark transformation when a grid file is missing.
- Check value: the demo parcel measures 640.48 acres in EPSG:26949 and 640.51 acres geodesically.

## The Parcel object

Produced by a parcel source adapter. Every adapter produces this shape regardless of what its upstream looks like.

| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| `county_fips` | string | yes | From the region file, not the upstream |
| `apn_normalized` | string | yes | See [Parcel identity](#parcel-identity) |
| `apn_raw` | string | yes | As the source displays it |
| `geometry` | GeoJSON Polygon or MultiPolygon | yes | CRS84, 2D. Adapters drop Z and M |
| `computed_acres` | float | yes | Planar area of `geometry` in the region's measurement CRS. Unit `acres`. Greater than 0 |
| `assessor_acres` | float or null | no | The source's own acreage figure. A tax-roll number, not a deed or survey. Unit `acres`. Greater than 0 when present |
| `owner_name_raw` | string or null | no | Unmodified. Null when the source has none |
| `owner_name_normalized` | string or null | no | `normalize_owner(owner_name_raw)`. Null when the owner is blank or redacted |
| `owner_norm_version` | string | yes | The `normalize_owner` version that produced the field above, e.g. `owner-norm@1` |
| `owner_redacted` | bool | yes | True when the source marks the owner as withheld |
| `mail_address` | MailAddress or null | no | See below |
| `jurisdiction` | string or null | no | Incorporated city or town, or `<COUNTY NAME> COUNTY (UNINCORPORATED)` |
| `zoning` | string or null | no | The source's zoning string, uninterpreted. Placeholder text maps to null |
| `plss` | string or null | no | Section, township and range (Public Land Survey System) as the source writes it. Maricopa: `9 4N 5W` |
| `last_sale_date` | date or null | no | |
| `last_sale_price` | int or null | no | The deed's total consideration, in dollars. One deed may cover many parcels |
| `last_sale_deed_id` | string or null | no | Recording number of the deed that carried the last sale. Null when the source cannot tie a deed to that sale |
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

The model normalizes each field: runs of whitespace, tabs and newlines included, collapse to one space, both ends are stripped, and an empty result becomes null. A MailAddress whose fields are all null is stored as `mail_address: null`. Nothing else is changed: no case changes and no abbreviation expansion. Addresses are not standardized or geocoded.

### Rules

- `assessor_acres` and `computed_acres` are both reported and never reconciled.
- Adapters map a blank source value to null on every nullable field. A record with a blank required field is logged and skipped, like an APN mismatch.
- A source record whose geometry has zero area is logged and skipped, like an APN mismatch. So `get_by_id` returns `None` for it, and the API answers 404.
- The `ownership` answer carries a caveat when they differ by more than `acreage_gap_caveat_fraction` of `assessor_acres`.
- Blank and redacted owners never enter owner matching, and are never filled in from another source.

## Owner name normalization

`normalize_owner()` is one shared engine function. Adapters call it and never implement their own.

It is deterministic and versioned. The current version is `owner-norm@1`. Every Parcel records the version that produced its `owner_name_normalized`.

**Steps in `owner-norm@1`.**

1. Uppercase.
2. Replace `&` with ` AND `. Replace `.` and `,` with a space.
3. Collapse internal whitespace.
4. Replace these whole-token sequences:

   | From | To |
   | --- | --- |
   | `L L C` | `LLC` |
   | `L P`, `LIMITED PARTNERSHIP` | `LP` |
   | `INCORPORATED` | `INC` |
   | `CORPORATION` | `CORP` |
   | `COMPANY` | `CO` |
   | `ET AL` | `ETAL` |
   | `ET UX` | `ETUX` |

5. Strip leading and trailing characters other than A–Z and 0–9. Hyphens and apostrophes inside names stay.
6. Strip a leading `THE`.
7. Do not reorder names. Do not merge trustee variants: `SMITH JOHN TR` and `SMITH JOHN` stay separate.

**Match key.** The normalized name with these role tokens removed: `TR`, `TRS`, `TRUSTEE`, `TRUSTEES`, `ETAL`, `ETUX`, `EST`. The match key is used only to find candidates and to build the upstream owner search.

**Rollup.** `owner_portfolio` partitions the parcels that `get_by_owner` returns:

| List | Rule |
| --- | --- |
| `matched` | `owner_name_normalized` equals the subject's. The subject parcel is always included |
| `candidates` | Not matched, and either the match keys are equal or the normalized names are within `candidate_max_edit_distance` (Levenshtein) of each other |

- Only `matched` parcels count toward any total or block. `candidates` are listed separately and never summed.
- Candidates are limited to what the upstream search returned. A near-miss that differs inside the search prefix is not found.

## Parcel source port

```python
BBox = tuple[float, float, float, float]   # (min_lon, min_lat, max_lon, max_lat), CRS84

@dataclass(frozen=True)
class Page:
    parcels: tuple[Parcel, ...]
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
    async def get_by_deed(self, county_fips: str, deed_id: str, limit: int) -> Page: ...
    async def get_recent_sales(self, county_fips: str, bbox: BBox, since: date, min_assessor_acres: float, limit: int) -> Page: ...
```

| Situation | Behavior |
| --- | --- |
| Nothing found | `get_by_id` returns `None`. The other methods return an empty result |
| County or point outside `coverage` | Same as nothing found |
| Upstream error, timeout, or 429/5xx after retries | Raise `SourceUnavailable` |
| More results than `limit` | Return `limit` parcels with `truncated=True` |

- `limit` is at least 1. Callers guarantee it, and adapters may assume it.
- An adapter raises `SourceUnavailable` with a message that starts with its `name`, and chains the upstream error: `raise SourceUnavailable("maricopa: read timed out") from error`. The message never includes request parameters.

| Method | Returns |
| --- | --- |
| `get_by_point` | Every parcel that intersects the point, so a point on a shared lot line returns both neighbors. Stacked condominium parcels share a footprint. No MVP route calls it; the viewer selects parcels from `/parcels` features |
| `get_by_bbox` | Every parcel that intersects the bbox, a shared edge included. May over-return; the engine re-filters |
| `get_by_owner` | Every parcel whose raw owner name could match `owner_query`. Favors recall and may over-return. The engine classifies the results |
| `get_by_deed` | Every parcel in the county whose `last_sale_deed_id` equals `deed_id`. Empty for an adapter whose source has no deed ids |
| `get_recent_sales` | Every parcel in the bbox whose last sale is on or after `since` and whose assessor acreage is at least `min_assessor_acres`, newest sale first. May over-return; the engine re-filters |

**Routing.** The engine holds one adapter per county, taken from the region files. Id, owner, deed and sales lookups go to that county's adapter. Point and bbox lookups go to every loaded adapter, and the results are merged. The demo loads one.

| Adapter | Status | Coverage | Upstream |
| --- | --- | --- | --- |
| `maricopa` | implemented | `04013` | Maricopa County Assessor, ArcGIS REST, `MaricopaDynamicQueryService` layer 3 |
| `regrid` | stub | From app config | Regrid parcel data (licensed, national) |
| `maricopa_bulk` | planned | `04013` | The Assessor's free Parcel Spatial Files and Secured Master downloads |

## Adapter: `maricopa`

Upstream: `https://gis.mcassessor.maricopa.gov/arcgis/rest/services/MaricopaDynamicQueryService/MapServer/3`, layer "Parcels". It stores geometry in EPSG:3857 and returns at most 1,000 features per request (`maxRecordCount`).

Requests follow [ArcGIS REST conventions](#arcgis-rest-conventions). `outFields` lists exactly the Maricopa fields in the mapping table.

| Method | Query |
| --- | --- |
| `get_by_id` | `where=APN='<apn_normalized>'` |
| `get_by_point` | `geometry=<lon>,<lat>`, `geometryType=esriGeometryPoint` |
| `get_by_bbox` | `geometry=<min_lon>,<min_lat>,<max_lon>,<max_lat>`, `geometryType=esriGeometryEnvelope` |
| `get_by_owner` | `where=OWNER_NAME LIKE '<raw>%' OR OWNER_NAME LIKE '<key>%' OR OWNER_NAME LIKE 'THE <key>%'`. `<raw>` is the first two tokens of the uppercased raw query; `<key>` is the first two tokens of its match key (or the only token) |
| `get_by_deed` | `where=DEED_NUMBER='<deed_id>'`, then the deed-date check below |
| `get_recent_sales` | The bbox envelope; `where=DEED_DATE >= DATE '<since>' AND LAND_SIZE >= <min_assessor_acres × 43,560>`, where `DATE '…'` is a standardized-query date literal and `LAND_SIZE` is in square feet; and `orderByFields=DEED_DATE DESC, OBJECTID`, so a hit cap drops the oldest sales |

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
| `last_sale_deed_id` | `DEED_NUMBER`, `DEED_DATE` | `DEED_NUMBER` when `DEED_DATE` (epoch milliseconds, UTC) falls on or after `SALE_DATE` and within 180 days of it. Otherwise null |

**Fields never used.**

| Field | What it holds |
| --- | --- |
| `Shape_Area`, `Shape_Length` | Web Mercator measurements. `Shape_Area` for the 640-acre demo parcel is 927.9 acres' worth of square metres |
| `FCV_*`, `LPV_*` | Assessed values, stored as space-padded text with commas |

### Fixture checks

Observed on the live service on 2026-09-29. Recorded fixtures should reproduce them.

| Check | Expected |
| --- | --- |
| Demo parcel `503-85-011` | `LAND_SIZE` 27,878,400 (640.00 acres). Owner `DOUGLAS RANCH LAND COMPANY LLC`. `JURISDICTION` `BUCKEYE`. `STR` `9 4N 5W` |
| Its last sale | `SALE_DATE` `06/01/2022`, `SALE_PRICE` `50000000`, `DEED_NUMBER` `20220509878`, `DEED_DATE` 2022-06-17 |
| Parcels on deed `20220509878` | 61, totaling 33,445.6 assessor acres |
| `OWNER_NAME LIKE 'DOUGLAS RANCH%'` | 62 parcels |
| Parcels with a blank owner | 3,746 |
| Owners containing `REDACTED` | 1 |
| Distinct `JURISDICTION` values | 26 cities and towns, `NO CITY/TOWN`, and null |
| Split-letter APN | `101-09-018A` normalizes to `10109018A` |
| Recent sales of 5+ acre parcels since 2021-10-01, in the bbox of a 16,000 m circle around the demo parcel's centroid | 759, measured 2026-10-01 |

## Adapter: `regrid` (stub)

Not implemented. The class exists, reads `coverage` from app config, and raises `NotImplementedError` from every method.

Mapping from Regrid's published schema, for when it is built:

| Parcel field | Regrid field |
| --- | --- |
| `county_fips` | From the region file. `geoid` (state + county FIPS) must agree |
| `apn_raw` | `parcelnumb` |
| `apn_normalized` | Engine normalization of `parcelnumb`. Regrid's `parcelnumb_no_formatting` removes non-alphanumerics the same way and must agree |
| `assessor_acres` | `gisacre` (acreage provided by the source) |
| `owner_name_raw` | `unmodified_owner` when present, else `owner`. Regrid standardizes `owner` |
| `mail_address.line1` | `mailadd` |
| `mail_address.line2` | `mail_address2` |
| `mail_address.city` | `mail_city` |
| `mail_address.state` | `mail_state2` |
| `mail_address.postal_code` | `mail_zip` |
| `mail_address.country` | `mail_country` |
| `mail_address.care_of` | `careof` |
| `zoning` | `zoning` |
| `plss` | `plss_section`, `plss_township`, `plss_range`, joined with spaces |
| `last_sale_date` | `saledate` |
| `last_sale_price` | `saleprice` |
| `last_sale_deed_id` | None. Always null |
| `jurisdiction` | None. Always null |

- `ll_uuid` is Regrid's parcel ID that stays stable across county refreshes. No Parcel field holds it until lineage is built.
- `ll_gisacre` is Regrid's own computed area. The engine computes `computed_acres` itself and ignores it.
- With no deed ids, `comps` cannot group multi-parcel sales. It says so in a caveat.

## The LayerAnswer record

Every layer returns this and nothing else. The dossier assembler sets `from_cache` and `stale`; the layer never does.

```json
{
  "layer": "slope",
  "layer_version": "1",
  "parcel_id": ["04013", "50385011"],
  "question": "Is the grade buildable?",
  "value": 2.3,
  "units": "percent",
  "statistic": "mean",
  "verdict": "pass",
  "threshold_set": "solar-utility-scale@0.4.0",
  "rule": "mean_slope_pct 2.3 <= pass_max_pct 5.0",
  "source": "USGS 3D Elevation Program (3DEP) bare-earth DEM",
  "source_date": null,
  "fetched_at": "2026-09-30T19:04:11Z",
  "from_cache": false,
  "stale": false,
  "resolution_m": 10,
  "positional_error_m": null,
  "positional_error_basis": null,
  "method": "Horn slope on a 10 m elevation grid exported in EPSG:26949; mean over cells inside the parcel buffered inward 10 m",
  "caveats": [],
  "detail": { "max_slope_pct": 11.4, "fraction_over_pass_max": 0.031, "fraction_over_flag_max": 0.004, "cell_count": 25640 }
}
```

(The values in this example are illustrative.)

| Field | Type | Notes |
| --- | --- | --- |
| `layer` | string | Registry key. Stable, machine-facing |
| `layer_version` | string | The `version` of the layer that produced this answer. The version half of `name@version` |
| `parcel_id` | `[county_fips, apn_normalized]` | The parcel this answer is about |
| `question` | string | Plain-English question. Default export header |
| `value` | number, string, or null | Null when `verdict` is `unknown`, `unavailable`, `not_evaluated` or `not_applicable`, and when a proximity layer finds nothing within its search radius |
| `units` | enum or null | From the units list below. Set exactly when `value` is a number |
| `statistic` | enum or null | `mean`, `median`, `min`, `sum`, `fraction`, `categorical`. Null exactly when `value` is null |
| `verdict` | enum | See [Verdicts](#verdicts) |
| `threshold_set` | string or null | `name@version` of the threshold file this answer read. Null only when it read no threshold key |
| `rule` | string or null | The comparison that decided the verdict, rendered as text. Not executable. Present when `verdict` is `pass`, `flag` or `fail`. Null for `info`, `unavailable`, `not_evaluated` and `not_applicable`. Either for `unknown`: present when a comparison decided it (flood's `undetermined_fraction`), null when none ran. Format in [Threshold file format](#threshold-file-format) |
| `source` | string | See the table below |
| `source_date` | date or null | When the publisher last updated the data. Null when the publisher states none. Never filled with `fetched_at` |
| `fetched_at` | datetime | See the table below |
| `from_cache` | bool | True when the assembler served this answer from the cache. Never true on an `unavailable` answer |
| `stale` | bool | True when the assembler served this answer past its cache lifetime because the source failed. `from_cache` is then true too |
| `resolution_m` | number or null | Raster cell size. Null for vector sources. Greater than 0 when present |
| `positional_error_m` | number or null | The constraint's horizontal error. ε is `detail.epsilon_m`. Null when the layer makes no geometric comparison. Greater than 0 when present |
| `positional_error_basis` | enum or null | `published`, `map_scale` or `assumed`. Null exactly when `positional_error_m` is null |
| `method` | string | How `value` was derived from `source`. Names every threshold key that selects which features count, with its value |
| `caveats` | list of string | Machine-generated flags |
| `detail` | object | An object of JSON values: null, bool, number, string, and lists and objects of these. Dates are `YYYY-MM-DD` strings. See [Detail keys](#detail-keys) |

- A non-null `value` carries its layer's `statistic` and `units`. A null `value` has both null.
- A number `value` lies inside its unit's range. See [Units](#units).

| Case | `source` | `method` | `fetched_at` |
| --- | --- | --- | --- |
| Normal | The dataset's name as its publisher gives it | How `value` was derived | When the data was pulled |
| Parcel layers | The parcel source's dataset, e.g. `Maricopa County Assessor parcels` | How `value` was derived | When the Parcel data was pulled |
| `unavailable` | The dataset's name | `request failed: <error class>` | When the failed attempt started |
| Stubs | `none` | `not evaluated in this build` | When the dossier was assembled |

### Units

| Unit | Used for | Range |
| --- | --- | --- |
| `percent` | Slope gradient: rise ÷ run × 100. Never a share. Shares are `fraction` | Not negative. No upper bound: a 45° slope is 100% |
| `fraction` | Shares from 0 to 1 | 0 to 1 |
| `m` | Distance, length | Not negative |
| `acres` | Area | Not negative |
| `usd_per_acre` | Price per area | Not negative |

Categorical values have `units: null`.

### Positional error basis

| Basis | Meaning |
| --- | --- |
| `published` | The publisher states a horizontal accuracy for the dataset |
| `map_scale` | Derived from the source's compilation scale under the National Map Accuracy Standards: for scales of 1:20,000 or smaller, 90% of well-defined points within 1/50 inch at map scale. 1:24,000 gives 12.2 m |
| `assumed` | No published figure exists. The value comes from the layer registry and is a guess |

Every figure is treated as a 90% value.

### Detail keys

`detail` has two tiers.

1. **Documented keys.** Each layer lists the keys it guarantees in the [Layer registry](#layer-registry). They are contract, and projections may read them. They are always present. A key the answer could not compute is null. Removing or renaming one changes the layer's `version`.
2. **Extras.** Any other key. Free-form. No consumer may require one.

## Verdicts

| Verdict | Meaning |
| --- | --- |
| `pass` | Measured, inside the threshold |
| `flag` | Measured, and near the threshold, partially violating it, or uncertain within positional error |
| `fail` | Measured, outside the threshold |
| `info` | Answered. No threshold applies |
| `unknown` | The answer exists in the world but not in any source available here: no coverage, no determination, or not public in this region |
| `unavailable` | The source errored, timed out, or rate-limited |
| `not_evaluated` | No source is wired for this layer in this build or region |
| `not_applicable` | The question is meaningless for this parcel. No current layer returns it |

- The table's order is canonical. `verdict_counts` lists its keys in this order.
- `worst_verdict` ranks `fail` over `flag` over `pass` and ignores the other five. It is null when no answer is `pass`, `flag` or `fail`.
- A layer never raises on upstream failure. It catches the error and returns `unavailable`, with `method` set to `request failed: <error class>` and at least one caveat describing the failure. `<error class>` is the exception's class name alone, such as `ReadTimeout`: no module path and no message. When the error is `SourceUnavailable`, one caveat is its message, unchanged.

## Positional uncertainty: the ε band

Every `overlap` and `proximity` answer is evaluated at the mapped position and at two bounds, with the constraint moved by ε. An ε band, also called a Perkal band, is a strip of width ε on each side of a boundary.

```
ε = sqrt(parcel_positional_error_m² + constraint_positional_error_m²)
```

`parcel_positional_error_m` comes from the region file. The constraint's error comes from the layer registry.

**Steps.** All in the region's measurement CRS.

1. Select the qualifying constraint features and union them. `land_status` unions per category.
2. **Overlap.** Intersect the union with the parcel three times: as mapped, buffered by −ε (lower bound), and buffered by +ε (upper bound). An overlap under 1 m² counts as 0.
3. **Distance.** `d` is the distance from the parcel to the union, 0 when they intersect. The lower bound is `max(0, d − ε)`. The upper bound is 0 when the union intersects the parcel buffered inward by ε, and `d + ε` otherwise. This is the only place the parcel is buffered.
4. Evaluate the layer's verdict rule at both bounds. When the two verdicts differ, the verdict is `flag`, `boundary_uncertain` is true, and `caveats` gains `<layer>: verdict changes within ε = <ε> m`.

### Overlap keys

Documented `detail` keys on every overlap answer. For `land_status`, "the constraint" is the union of every category in `fail_categories` and `flag_categories`.

| Key | Type | Unit | Meaning |
| --- | --- | --- | --- |
| `overlap_fraction` | float | `fraction` | Overlapping area ÷ parcel area, constraint as mapped |
| `overlap_fraction_min` | float | `fraction` | Same, constraint buffered inward by ε |
| `overlap_fraction_max` | float | `fraction` | Same, constraint buffered outward by ε |
| `overlap_acres` | float | `acres` | Overlapping area, constraint as mapped |
| `epsilon_m` | float | `m` | ε |
| `boundary_uncertain` | bool |  | The verdicts at the two bounds differ |

Example: a flood answer on a 40-acre square parcel where a 12.1 m strip (3%) overlaps the Special Flood Hazard Area, with ε = 30.4 m.

```json
"detail": {
  "overlap_fraction": 0.030,
  "overlap_fraction_min": 0.0,
  "overlap_fraction_max": 0.106,
  "overlap_acres": 1.2,
  "epsilon_m": 30.4,
  "boundary_uncertain": true,
  "zones": ["AE", "X"],
  "floodway_fraction": 0.0,
  "undetermined_fraction": 0.0
}
```

Pass at the lower bound, fail at the upper: the verdict is `flag`.

### Distance keys

Documented `detail` keys on every distance answer.

| Key | Type | Unit | Meaning |
| --- | --- | --- | --- |
| `distance_m` | float or null | `m` | Parcel boundary to the nearest qualifying feature. 0 when they intersect. Null when nothing qualifies within `search_radius_m` |
| `distance_min_m` | float or null | `m` | Lower bound, per the steps above |
| `distance_max_m` | float or null | `m` | Upper bound, per the steps above |
| `search_radius_m` | float | `m` | How far the layer looked |
| `epsilon_m` | float | `m` | ε |
| `boundary_uncertain` | bool |  | The verdicts at the two bounds differ |

When nothing qualifies within `search_radius_m`, the verdict is evaluated as if the distance exceeded it.

## Layer kinds

| Kind | Reads | Computes | Layers |
| --- | --- | --- | --- |
| `parcel` | The parcel port | Facts about the parcel, its owner and nearby sales | `ownership`, `owner_portfolio`, `comps` |
| `overlap` | Polygon features from an ArcGIS feature layer | Overlap fractions, with the ε band | `flood`, `wetlands`, `land_status` |
| `proximity` | Line features from an ArcGIS feature layer or a local file | Distance to the nearest qualifying feature and length inside the parcel, with the ε band | `hydrology`, `transmission` |
| `raster` | An ArcGIS ImageServer | Statistics over the raster cells inside the parcel | `slope` |
| `stub` | Nothing | A `not_evaluated` answer that names what is missing | `species`, `permits` |

`overlap`, `proximity`, `raster` and `stub` each have one implementation. A layer of those kinds is a short module that sets the kind's parameters:

| Kind | Parameters |
| --- | --- |
| `overlap` | Endpoint and layer id, `outFields`, a category function (feature → category or null), constraint error and basis |
| `proximity` | Endpoint and layer id, or a snapshot name from app config; `outFields`; a class function; a qualifying predicate; `search_radius_m`; constraint error and basis |
| `raster` | ImageServer endpoint, pixel size, margin, the local computation |
| `stub` | The planned source, as text, and a caveat template that may name Parcel fields |

Each `parcel` layer is its own module.

### Upstream endpoints

| Layer | Endpoint | Layer | Checked |
| --- | --- | --- | --- |
| `flood` | `https://hazards.fema.gov/arcgis/rest/services/public/NFHL/MapServer` | 28, Flood Hazard Zones | Confirm when wiring |
| `wetlands` | `https://fwspublicservices.wim.usgs.gov/wetlandsmapservice/rest/services/Wetlands/MapServer` | 0, Wetlands | Confirm when wiring |
| `land_status` | `https://gis.blm.gov/arcgis/rest/services/lands/BLM_Natl_SMA_LimitedScale/MapServer` | 1, Surface Management Agency (query enabled, 2,000 per request) | 2026-09-29 |
| `hydrology` | `https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer` | 6, Flowline - Large Scale (2,000 per request) | 2026-09-29 |
| `slope` | `https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer` | `exportImage` | Confirm when wiring |
| `transmission` | App config `snapshots.transmission` | Local file | None |

"Confirm when wiring" means the endpoint and layer id come from published references but were not fetched while writing this file. Wiring a layer starts by reading its metadata.

## Layer protocol

```python
class Layer(Protocol):
    key: str
    kind: Literal["parcel", "overlap", "proximity", "raster", "stub"]
    question: str
    version: str
    freshness_class: Literal["volatile", "slow", "static", "frozen"] | None   # None for stubs
    statistic: Statistic | None
    units: Unit | None
    documented_keys: Mapping[str, Any]   # documented detail key → its type

    async def answer(self, parcel: Parcel, ctx: LayerContext) -> LayerAnswer: ...

class ProximityLayer(Layer, Protocol):
    search_radius_m: float

@dataclass(frozen=True)
class LayerContext:
    thresholds: ThresholdSet
    region: Region
    parcels: ParcelSource        # the adapter for parcel.county_fips
    http: httpx.AsyncClient
    now: datetime                # injected, for lookbacks and tests
```

- `documented_keys` holds every key the layer's registry entry documents, with its type. The projection loader checks each `<layer>.detail.…` path against it, including paths below a structured key, such as `comps.detail.subject_sale.usd_per_acre`.
- Every `proximity` layer is a `ProximityLayer`. The threshold loader checks its distance thresholds against `search_radius_m`.

## Layer registry

| `layer` | Kind | Demo | Question | Source | Positional error | Freshness | Statistic | Units |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ownership` | parcel | live | Who owns it, and where do we mail them? | Parcel port | none | `volatile` | `categorical` | none |
| `owner_portfolio` | parcel | live | What else does the owner hold, and how much of it is one block? | Parcel port | none | `volatile` | `sum` | `acres` |
| `comps` | parcel | live | What has nearby land sold for, per acre? | Parcel port | none | `volatile` | `median` | `usd_per_acre` |
| `slope` | raster | live | Is the grade buildable? | USGS 3D Elevation Program (3DEP) bare-earth DEM | none (10 m cells) | `static` | `mean` | `percent` |
| `flood` | overlap | live | Is it in a FEMA flood hazard area? | FEMA National Flood Hazard Layer (NFHL) | 30 m, `assumed` | `slow` | `fraction` | `fraction` |
| `wetlands` | overlap | live | Are there mapped wetlands? | USFWS National Wetlands Inventory (NWI) | 12.2 m, `map_scale` | `slow` | `fraction` | `fraction` |
| `land_status` | overlap | live | Who manages the surface? | BLM Surface Management Agency (SMA) | 30 m, `assumed` | `slow` | `categorical` | none |
| `hydrology` | proximity | live | Do streams or canals cross it? | USGS National Hydrography Dataset (NHD) | 12.2 m, `map_scale` | `static` | `min` | `m` |
| `transmission` | proximity | live, from a file | How far to the nearest qualifying transmission line? | HIFLD Open transmission lines, archived snapshot | 50 m, `assumed` | `frozen` | `min` | `m` |
| `species` | stub | `not_evaluated` | Any listed-species risk? | USFWS IPaC (planned) | none | none | none | none |
| `permits` | stub | `not_evaluated` | What permits are required? | None | none | none | none | none |

HIFLD is DHS's Homeland Infrastructure Foundation-Level Data program. IPaC is USFWS's Information for Planning and Consultation screening tool.

Each threshold key named below is defined in [Threshold file format](#threshold-file-format).

### `ownership`

- **Value.** `owner_name_raw`. Null when the owner is blank or redacted. Statistic `categorical`, units null.
- **Verdict.** `info`. `unknown` when the owner is blank or redacted.
- **Caveats.** Owner redacted at the source. Assessor and computed acres differ by more than `acreage_gap_caveat_fraction`.
- **Documented keys.** `owner_redacted` (bool), `acreage_gap_fraction` (float or null, `fraction`: the absolute acreage difference ÷ `assessor_acres`).

### `owner_portfolio`

- **Reads.** `ctx.parcels.get_by_owner(county_fips, owner_name_raw, limit=2000)`, then the partition in [Owner name normalization](#owner-name-normalization). A truncated result adds a caveat.
- **Blocks.** Two matched parcels are in the same block when the distance between their polygons is at most `contiguity_gap_m` + 0.5 m. Blocks are connected components.
- **Value.** Acres of the block that contains the subject parcel: the sum of `computed_acres`. Statistic `sum`, units `acres`.
- **Verdict.** `pass` at or above `pass_min_block_acres`, `flag` at or above `flag_min_block_acres`, otherwise `fail`. `unknown` when the owner is blank or redacted.
- **Documented keys.** `matched_count`, `matched_acres` (float, `acres`), `matched_apns` (list of `apn_raw`), `block_parcel_count`, `block_count`, `largest_block_acres` (float, `acres`), `candidates` (list of `{apn_raw, owner_name_raw, computed_acres}`, with `computed_acres` a float in `acres`), `truncated`.

### `comps`

- **Steps.**
  1. Call `ctx.parcels.get_recent_sales` over the bbox that contains a circle of `radius_m` around the subject's centroid, with `since` = `ctx.now` minus `lookback_years`, `min_assessor_acres` = `min_parcel_acres`, and `limit=5000`.
  2. Keep parcels whose centroid lies within `radius_m` of the subject's centroid, whose `last_sale_date` is on or after `since`, whose `assessor_acres` is at least `min_parcel_acres`, and whose `last_sale_price` is at least `min_price_usd`.
  3. Group them by `last_sale_deed_id`. A parcel with no deed id is its own group.
  4. For each deed, call `ctx.parcels.get_by_deed(county_fips, deed_id, limit=2000)`. Drop the group when its parcels disagree on sale date or price, when any of them lacks `assessor_acres`, or when its `get_by_deed` page is truncated. Otherwise the group's acres are the sum of `assessor_acres` over every parcel on the deed, including parcels outside the radius, and its price is the shared `last_sale_price`. The size floor in steps 1 and 2 decides only which deeds are found: a deed is found when any one of its parcels clears it, and this step still sums every parcel on it.
  5. Drop groups smaller than `min_group_acres`.
  6. Each group's price per acre is its price ÷ its acres.
  7. The subject's own last sale, grouped the same way, is reported as `subject_sale` whether or not it falls in the lookback. Its deed is left out of the median.
- **Value.** The median price per acre across the remaining groups. Statistic `median`, units `usd_per_acre`.
- **Verdict.** `info`. `unknown` when no group remains. `unknown`, without querying, when the region sets `sale_prices_public: false`.
- **Caveats.** Always: `Prices are each deed's total consideration divided by the deed's total assessor acres.` Always: `A deed's acreage counts only parcels whose last sale is still that deed. Parcels resold or split since are missing, which overstates price per acre.` Always: `Sales are found through parcels of <min_parcel_acres> acres or more; a deed made only of smaller parcels is not counted.` When results were truncated, when groups were dropped, and when groups lack a deed id: one line each, with counts.
- **Documented keys.** `sale_count` (deed groups in the median), `sales` (list of `{deed_id, sale_date, price_usd, parcel_count, acres, usd_per_acre}`, with `acres` a float in `acres` and `usd_per_acre` a float in `usd_per_acre`), `subject_sale` (same shape, or null), `radius_m`, `lookback_years`, `truncated`.

Check value: the demo parcel's `subject_sale` is deed `20220509878`, 61 parcels, 33,445.6 acres, $50,000,000, $1,494.96 per acre ($1,495 displayed).

### `slope`

- **Reads.** 3DEP bare-earth elevation through the ImageServer's `exportImage`: the parcel's bbox plus a 30 m margin, expressed in the region's measurement CRS, with `bboxSR` and `imageSR` both set to it, 10 m pixels (`size` = bbox extent ÷ 10 m), `format=tiff`, `pixelType=F32`, `interpolation=RSP_BilinearInterpolation`.
- **Computation.** Slope in percent from the exported grid with Horn's method (the 3×3 finite-difference method GDAL and ArcGIS use): 100 × √((∂z/∂x)² + (∂z/∂y)²). The grid is cast to float64 before slope is computed.
- **Zone.** Cells whose centres fall inside the parcel buffered inward by 10 m. When that zone is empty, the whole parcel is used and a caveat says so. NoData cells are excluded. When no valid cell remains, the verdict is `unknown`.
- **Value.** Mean slope in percent. Statistic `mean`, units `percent`.
- **Verdict.** `pass` at or below `pass_max_pct`, `flag` at or below `flag_max_pct`, otherwise `fail`. No ε band.
- **Documented keys.** `max_slope_pct` (float, `percent`), `fraction_over_pass_max` (float, `fraction`), `fraction_over_flag_max` (float, `fraction`), `cell_count`.
- **Check value.** A synthetic plane rising 5 m per 100 m reads 5.0% everywhere inside the zone.

### `flood`

- **Reads.** The NFHL flood hazard zones (`S_FLD_HAZ_AR`). Fields: `FLD_ZONE`, `ZONE_SUBTY`, `SFHA_TF`.
- **Constraint.** Polygons with `SFHA_TF = 'T'`. That is FEMA's Special Flood Hazard Area: the 1%-annual-chance zones defined in 44 CFR 59.1, including A, AE, AH, AO, AR, A99, V and VE.
- **Undetermined.** Area in zone `D`, in `AREA NOT INCLUDED`, or covered by no NFHL polygon.
- **Value.** `overlap_fraction` of the Special Flood Hazard Area. Statistic `fraction`, units `fraction`.
- **Verdict.** `unknown` when `undetermined_fraction` exceeds `max_undetermined_fraction`. Otherwise `pass` at 0, `flag` above 0 up to `flag_max_fraction`, `fail` above it. The ε band applies.
- **Documented keys.** The overlap keys, `zones` (distinct `FLD_ZONE` values present), `floodway_fraction` (float, `fraction`: share inside polygons whose `ZONE_SUBTY` contains `FLOODWAY`), `undetermined_fraction` (float, `fraction`).

### `wetlands`

- **Reads.** NWI polygons. Fields: `ATTRIBUTE` (the Cowardin classification code, e.g. `R4SBC` for an intermittent riverine streambed), `WETLAND_TYPE`.
- **Value.** `overlap_fraction` of any wetland polygon. Statistic `fraction`, units `fraction`.
- **Verdict.** `pass` at 0, `flag` above 0 up to `flag_max_fraction`, `fail` above it. The ε band applies.
- **Caveats.** Always: `NWI polygons are photo-interpreted, not a jurisdictional delineation.` Always: `NWI coverage is not checked. An unmapped area reads as no wetlands.`
- **Documented keys.** The overlap keys, `types` (distinct `WETLAND_TYPE` values present).

### `land_status`

- **Reads.** SMA polygons. Fields: `ADMIN_DEPT_CODE`, `ADMIN_AGENCY_CODE`. The non-federal codes may appear in either field; map whichever is present.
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
  | `OTHER_FEDERAL` | Any other agency code whose `ADMIN_DEPT_CODE` is a federal department (`DOI`, `USDA`, `DOD`, `DOE`, `DHS`, `DOC`, `DOJ`, `DOL`, `DOS`, `DOT`, `DOTR`, `HUD`, `VA`, `OTHFE`) |
  | `STATE` | `ST` |
  | `LOCAL` | `LG` |
  | `PRIVATE_OR_UNKNOWN` | `PVT`, `UND`, or no SMA polygon |

- **Value.** The category with the largest share. Statistic `categorical`, units null.
- **Verdict.** `fail` when any category in `fail_categories` has a share above `min_fraction`. Otherwise `flag` when any category in `flag_categories` does. Otherwise `pass`. The ε band applies: the rule is evaluated once with every listed category shrunk by ε and once with every listed category grown by ε.
- **Caveats.** Always: `SMA is not a legal land-status record. Surface only; mineral estate not assessed.`
- **Documented keys.** The overlap keys (over the listed categories), `category_fractions` (category → share, floats in `fraction`), `doi_fraction` (float, `fraction`: sum of `BLM`, `TRIBAL`, `BOR`, `FWS` and `NPS`).

### `hydrology`

- **Reads.** NHD high-resolution flowlines. Field: `FCode` (NHD's five-digit feature code).
- **Classes.**

  | Class | FCode |
  | --- | --- |
  | `perennial` | 46006 |
  | `intermittent` | 46003 |
  | `ephemeral` | 46007 |
  | `stream_unclassified` | 46000 |
  | `canal` | 336xx |
  | `artificial_path` | 55800 (a flowline drawn through a water body or wide channel) |
  | `other` | Anything else |

- **Search radius.** 1,000 m.
- **Value.** Distance from the parcel to the nearest flowline in `flag_classes`. 0 when one crosses. Statistic `min`, units `m`.
- **Method.** Names `flag_classes`, for example `nearest perennial, intermittent, canal or artificial_path flowline`.
- **Verdict.** `flag` at 0, otherwise `pass`. The ε band applies.
- **Caveats.** Always: `NHD was retired on 2023-10-01 and is no longer maintained.` When an `artificial_path` qualifies: `Artificial path: the flowline runs through a water body or wide channel.`
- **Documented keys.** The distance keys, `length_m_by_class` (class → metres inside the parcel, floats in `m`).

### `transmission`

- **Reads.** A pinned local snapshot of the last HIFLD Open release of Electric Power Transmission Lines (the portal shut down on 2025-08-26). Fields: `VOLTAGE` (kV), `VOLT_CLASS`, `OWNER`, `STATUS`, `SOURCEDATE`, `SUB_1`, `SUB_2`.
- **Qualifying.** `VOLTAGE` at least `min_voltage_kv`. A line with a missing or non-positive `VOLTAGE` never qualifies.
- **Search radius.** 25,000 m.
- **Value.** Distance to the nearest qualifying line. Statistic `min`, units `m`.
- **Method.** Names the voltage floor, for example `distance in EPSG:26949 to the nearest line of 115 kV or more`.
- **Verdict.** `pass` at or below `pass_max_m`, `flag` at or below `flag_max_m`, otherwise `fail`. The ε band applies.
- **`source_date`.** The latest `SOURCEDATE` in the snapshot.
- **Version.** The snapshot's SHA-256, from app config, is part of the layer's `version`.
- **Caveats.** Always: `Pinned snapshot of a discontinued dataset. Substations not evaluated.`
- **Documented keys.** The distance keys, `line_voltage_kv`, `line_owner`, `line_substations` (`[SUB_1, SUB_2]` as given), `nearest_any_voltage_m` (float, `m`).

### `species`

- **Verdict.** `not_evaluated`. Value, statistic and units null.
- **Documented keys.** `planned_source`: `USFWS IPaC Location API. POST /location/api/resources with a GeoJSON polygon. Synchronous. Returns listed species by range, and critical habitat. An API key will be required.`

### `permits`

- **Verdict.** `not_evaluated`. Value, statistic and units null.
- **Caveats.** `No queryable permit source. Permitting authority: <jurisdiction>.` When `jurisdiction` is null: `No queryable permit source. Permitting authority unknown.`
- **Documented keys.** `jurisdiction` (from the Parcel), `planned_source` (null).

### Freshness classes

| Class | Layers | Cache lifetime |
| --- | --- | --- |
| `volatile` | `ownership`, `owner_portfolio`, `comps` | 24 hours |
| `slow` | `flood`, `wetlands`, `land_status` | 30 days |
| `static` | `slope`, `hydrology` | No expiry. Only a key change invalidates |
| `frozen` | `transmission` | No expiry. Only a key change invalidates. `source_date` shown in the UI |

Stub answers and `unavailable` answers are never cached.

## Source terms

Each region file carries the terms of its parcel source.

| `commercial_use` | Meaning |
| --- | --- |
| `permitted` | The source's terms allow commercial use |
| `prohibited` | They don't |
| `unconfirmed` | Not yet established. Treated as `prohibited` |

**Export rule.** It governs `/export`. JSON routes serve the single-user viewer and are not gated.

- Projection columns marked `contact: true` are filled only when the parcel's region has `commercial_use: permitted`. Otherwise their cells are blank.
- The loader marks `contact: true` on every column whose path yields owner or mailing data: `parcel.owner_name_raw`, `parcel.owner_name_normalized`, `parcel.mail_address` and its fields, `ownership.value`, `owner_portfolio.detail.candidates`.
- When columns are withheld, the row's `_.flags` gains `Owner contact withheld: <region id> terms <commercial_use>`.

**Maricopa.** `commercial_use: unconfirmed`. An inquiry is open with the Assessor on whether this prototype needs a Commercial Purpose request (form FOR-025).

**Federal layers.** NFHL, NWI, SMA, NHD, 3DEP and the HIFLD transmission snapshot are federal public data.

## The Dossier object

```json
{
  "parcels": [ { "...Parcel..." } ],
  "answers": [ { "...LayerAnswer..." } ],
  "threshold_set": "solar-utility-scale@0.4.0",
  "threshold_digest": "3f9a1c0b72de",
  "region_digest": "a41be8807c15",
  "worst_verdict": "flag",
  "verdict_counts": {
    "pass": 5, "flag": 2, "fail": 0, "info": 2,
    "unknown": 0, "unavailable": 0, "not_evaluated": 2, "not_applicable": 0
  },
  "aggregate": null,
  "assembled_at": "2026-09-30T19:04:12Z"
}
```

| Field | Type | Notes |
| --- | --- | --- |
| `parcels` | list of Parcel | At least one. N=1 is the common case |
| `answers` | list of LayerAnswer | Each names its parcel in `parcel_id` |
| `threshold_set` | string | `name@version` of the threshold file the dossier was assembled with |
| `threshold_digest` | string | First 12 hex characters of SHA-256 over the threshold file's bytes. The same value as in the [Cache](#cache) key |
| `region_digest` | string | First 12 hex characters of SHA-256 over the region file's bytes. The same value as in the [Cache](#cache) key |
| `worst_verdict` | enum or null | Derived from `answers`. `pass`, `flag`, `fail` or null. See [Verdicts](#verdicts) |
| `verdict_counts` | object | Derived from `answers`. Verdict → count, all eight verdicts |
| `aggregate` | object or null | See below |
| `assembled_at` | datetime | |

- Every parcel in a dossier is in one county, and appears once in `parcels`.
- `answers` holds one answer per layer per parcel. The model rejects a second answer for the same layer and parcel; that every registered layer answers is the assembler's rule.
- Each answer's `parcel_id` names a parcel in `parcels`. Each answer's `threshold_set` equals the dossier's, or is null.
- `verdict_counts` always lists all eight verdicts. It and `worst_verdict` pool every answer in the dossier, across parcels.
- `verdict_counts` and `worst_verdict` are derived from `answers`. On input they may be omitted; if present, they must equal the derived values.
- `worst_verdict` is never displayed without `verdict_counts` beside it.
- `aggregate` is null for N=1. For N>1 it is the object below. The demo build computes answers for every parcel and returns `aggregate` as null.

| `aggregate` field | Type | Meaning |
| --- | --- | --- |
| `total_assessor_acres` | float or null | Sum over parcels. Null if any parcel lacks it |
| `total_computed_acres` | float | Sum over parcels |
| `distinct_owners` | int | Distinct non-null `owner_name_normalized` values |
| `worst_verdict_by_layer` | object | Layer key → worst of `pass`, `flag`, `fail` across parcels, or null |

## Cache

SQLite. Two tables.

**Layer answers.**

```
key = (layer, layer_version, parcel_id, geometry_hash, parcel_source, threshold_digest, region_digest)
```

| Part | Definition |
| --- | --- |
| `layer_version` | `Layer.version` |
| `geometry_hash` | First 16 hex characters of SHA-256 over `shapely.to_wkb(g, output_dimension=2, byte_order=1)`, where `g` is the parcel geometry after `shapely.set_precision(g, 1e-7)` and `shapely.normalize(g)`. WKB is the well-known binary geometry encoding |
| `parcel_source` | `ParcelSource.name@version` |
| `threshold_digest` | First 12 hex characters of SHA-256 over the threshold file's bytes |
| `region_digest` | First 12 hex characters of SHA-256 over the region file's bytes |

**Parcels.** Keyed by `(parcel_source, parcel_id)`, with the `volatile` lifetime.

**Rules.**

- A served record keeps its original `fetched_at`.
- A row that fails validation is treated as a miss and refetched.
- An edit to a threshold or region file changes its digest, with or without a version bump.
- When `serve_stale_on_error` is on and a source fails, an expired entry is served instead of `unavailable`. The answer gets `from_cache: true`, `stale: true` and the caveat `Served past its cache lifetime; the source was unavailable.`

**Pre-warm.**

```
python -m onebigmap prewarm --region maricopa-az --thresholds solar-utility-scale --apn 503-85-011 [--apn ...]
```

Assembles a dossier for each APN and stores every answer and Parcel it touched, including the parcels that `owner_portfolio` and `comps` read.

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
| `orderByFields` | The layer's object-id field, whenever paging. `get_recent_sales` puts `DEED_DATE DESC` before it |
| `resultRecordCount` | The layer's `maxRecordCount`, read from the layer's metadata at startup |
| `resultOffset` | Advanced by the number of features received |

- Paging stops when a page returns fewer features than requested and carries no `exceededTransferLimit: true`. Esri JSON puts that flag at the top level. GeoJSON responses put it in the collection's `properties`. Check both.
- A 200 response whose body contains an `error` member is a failure.
- Timeouts, retries and concurrency come from app config. `Retry-After` is honored up to `retry_after_cap_s`. After the last retry, an adapter raises `SourceUnavailable` and a layer returns `unavailable`.
- Every request sends `User-Agent: one-big-map/<version> (+<contact>)`, with the contact from app config.

## App config format

`config/app.yaml`

```yaml
contact: ${OBM_CONTACT}             # an email or URL, sent in the User-Agent to every public service
cache_path: .cache/onebigmap.sqlite
serve_stale_on_error: true
timeouts_s: { connect: 5, read: 30, layer: 45, dossier: 90 }
retry: { attempts: 3, backoff_s: [0.5, 1, 2], retry_after_cap_s: 10 }
max_concurrency_per_host: 4
snapshots:
  transmission:
    path: data/snapshots/hifld-transmission-lines.gpkg
    sha256: <hex>
adapters:
  regrid: { coverage: [] }
```

- `contact` may be written as `${NAME}`, which the loader replaces with the environment variable `NAME`. Startup stops when `contact` is empty or names an unset variable. The committed file uses `${OBM_CONTACT}`, so no address is kept in the repo.
- A layer that exceeds `timeouts_s.layer` returns `unavailable`. The dossier returns whatever finished by `timeouts_s.dossier`, with `unavailable` for the rest.
- The snapshot's SHA-256 is checked at startup. A mismatch stops startup.

## Region file format

`config/regions/<id>.yaml`

```yaml
id: maricopa-az
name: Maricopa County, Arizona
county_fips: "04013"
parcel_source: maricopa
measurement_crs: EPSG:26949
bbox: [-113.34, 32.69, -111.08, 34.05]   # CRS84; extent of the Assessor's parcel layer, rounded outward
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

- No two region files name the same county.
- `parcel_source` names an adapter whose `coverage` includes the county.
- `sale_prices_public: false` makes `comps` return `unknown` without querying.
- `parcel_positional_error_m` enters ε for every overlap and distance answer on the region's parcels.
- `bbox` is `[min_lon, min_lat, max_lon, max_lat]` in CRS84 and covers the region's parcels. At startup it is padded by the largest `search_radius_m` among the loaded layers, before anything is filtered by it.

## Threshold file format

`config/thresholds/<name>.yaml`

```yaml
name: solar-utility-scale
version: 0.4.0
technology: solar_pv
notes: Starting values. Not confirmed by any customer.

ownership:
  acreage_gap_caveat_fraction: 0.02
  confidence: guess

owner_portfolio:
  pass_min_block_acres: 1000
  flag_min_block_acres: 320
  contiguity_gap_m: 0
  candidate_max_edit_distance: 2
  confidence: guess

comps:
  radius_m: 16000
  lookback_years: 5
  min_price_usd: 1000
  min_group_acres: 40
  min_parcel_acres: 5
  confidence: guess

slope:
  pass_max_pct: 5
  flag_max_pct: 8
  confidence: guess

flood:
  flag_max_fraction: 0.02
  max_undetermined_fraction: 0.5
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
  flag_classes: [perennial, intermittent, canal, artificial_path]
  confidence: guess

transmission:
  min_voltage_kv: 115
  pass_max_m: 3000
  flag_max_m: 8000
  confidence: guess
```

- Every block carries `confidence`: `guess`, `sourced` (published guidance; requires a `citation` key), or `customer` (stated by the organization using the file).
- The loader rejects missing keys and unknown keys.
- The loader rejects a proximity threshold larger than its layer's `search_radius_m`.
- `min_voltage_kv` is an integer, and the loader rejects anything else. It prints as digits, with no format.
- The file holds numbers and lists. The comparisons live in each layer's verdict rule in the [Layer registry](#layer-registry).
- Changing any value produces a new `version`. Cached answers keep the version that produced them.
- Threshold sets are per technology.

**`rule` text.** Each layer renders the comparison that decided its verdict as `<metric> <value> <op> <key> <threshold>`, for example `mean_slope_pct 2.3 <= pass_max_pct 5.0`. When the threshold is a constant, the key is left out: `sfha_fraction 0.000 == 0`. Under the ε band, every threshold the interval spans is listed: `sfha_fraction [0.000, 0.106] at ε 30.4 m spans 0, flag_max_fraction 0.020`. When a proximity layer finds nothing within `search_radius_m`, the rule states the bound: `<metric> > search_radius_m <radius> >= <key> <threshold>`. For example, `qualifying_line_distance_m > search_radius_m 25000.0 >= flag_max_m 8000.0`, or `flagged_flowline_distance_m > search_radius_m 1000.0 >= 0`. Numbers follow [Number formats](#number-formats).

| Layer | Metric name |
| --- | --- |
| `ownership` | none (`info`) |
| `owner_portfolio` | `block_acres` |
| `comps` | none (`info`) |
| `slope` | `mean_slope_pct` |
| `flood` | `sfha_fraction`, or `undetermined_fraction` for `unknown` |
| `wetlands` | `wetland_fraction` |
| `land_status` | `<category>_fraction` for the category that decided the verdict |
| `hydrology` | `flagged_flowline_distance_m` |
| `transmission` | `qualifying_line_distance_m` |

## Column projection format

`config/projections/<name>.yaml`

```yaml
name: land-screening-v1
confidence: guess
columns:
  - { header: APN,              from: parcel.apn_raw }
  - { header: County FIPS,      from: parcel.county_fips }
  - { header: Owner,            from: parcel.owner_name_raw }
  - { header: Mail address,     from: parcel.mail_address }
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
  - { header: Flags,            from: _.flags }
```

- `from` is a dotted path into the dossier. `parcel.*` reads the Parcel. `<layer>.*` reads that layer's LayerAnswer, including its documented `detail` keys and nothing else.
- Reserved paths: `_.caveats` collects the caveats of every answer for the row's parcel. `_.flags` is `_.caveats` plus the export notices from [Source terms](#source-terms).
- The loader checks every path against the Parcel model and each layer's documented keys at startup. An invalid path stops startup.
- A path that passes through a null renders an empty cell.
- `header` is optional. It defaults to the layer's `question` for layer paths and to the field name for parcel paths.
- `contact: true` marks columns governed by the export rule. The loader sets it on owner and mailing paths whether or not the file does.
- One row per parcel, in the order the `apn` parameters were given.

| Cell value | Rendered as |
| --- | --- |
| null | Empty |
| bool | `TRUE` or `FALSE` |
| number | Per [Number formats](#number-formats). No thousands separators |
| date | `YYYY-MM-DD` |
| object | Non-null parts joined with `, ` |
| list | Items joined with `; ` |

This column set is unconfirmed. See [`design.md`](design.md) for how it gets corrected.

## HTTP API

This table is normative. FastAPI's generated OpenAPI document must match it.

| Route | Returns |
| --- | --- |
| `GET /dossier?county=04013&apn=503-85-011&thresholds=solar-utility-scale` | Dossier. `apn` repeats, up to 50, all in `county`. Any APN formatting. Duplicates collapse to one |
| `GET /portfolio?county=04013&owner=<text>&thresholds=solar-utility-scale&limit=2000` | `{matched, candidates, blocks, truncated}`. The subject name is `normalize_owner(owner)`. `matched` and `candidates` are Parcel lists. `blocks` is a list of `{acres, apns}`, largest first. `limit` defaults to 2,000, maximum 2,000 |
| `GET /export?county=04013&apn=...&thresholds=solar-utility-scale&projection=land-screening-v1` | CSV per the projection. `text/csv; charset=utf-8`, header row first. Same `apn` rules as `/dossier` |
| `GET /parcels?bbox=<min_lon>,<min_lat>,<max_lon>,<max_lat>&limit=2000` | GeoJSON FeatureCollection. Each feature carries `county_fips`, `apn_raw` and `apn_normalized`. The collection carries a `truncated` member. `limit` defaults to 2,000, maximum 5,000 |

| Status | When |
| --- | --- |
| 404 | Any requested parcel is not in its county's source. The request fails as a whole |
| 422 | A malformed APN, more than 50 APNs, a bbox out of order, a limit under 1 or over its maximum, an unknown county, threshold set or projection |
| 503 | The parcel source is unavailable and no cached Parcel can be served. A failing layer does not cause a 503; it returns `unavailable` inside a 200 |

Error body:

```json
{ "error": { "code": "parcel_not_found", "message": "2 of 3 parcels not found in 04013", "missing_apns": ["50385099", "50385098"] } }
```

`code` is one of `parcel_not_found`, `invalid_parameter`, `source_unavailable`. `missing_apns` appears only with `parcel_not_found`.

## Deferred

Nothing here is built.

| Item | Status |
| --- | --- |
| Parcel lineage | No lineage table (IAAO, *Standard on Digital Cadastral Maps and Parcel Identifiers*, §7.3) |
| Town-assessed states | `parcel_id` would gain a third part, the county subdivision code |
| Non-disclosure states | Their regions set `sale_prices_public: false` |
| Land with no assessor parcel | Every layer except `ownership`, `owner_portfolio`, `comps` and `permits` needs only a geometry. A drawn-site input could reuse them |
| Related-party sales | Not filtered. The Assessor's free Sales Affidavits file could supply the flag |
| `maricopa_bulk` adapter | Its field mapping gets written from the file layouts when it is built |
| `species`, substations, `permits` | Stubs or omissions, as listed above |
| Datums | NATRF2022 and SPCS2022, NGS's replacements for NAD83 and State Plane, are not handled |
| Hydrology successor | USGS's 3D Hydrography Program (3DHP) replaces NHD |
| NHD waterbodies, NWI coverage gaps | Waterbody polygons are not read. NWI coverage is not checked |
