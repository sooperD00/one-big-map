# Answers: contract package review checks

Answers to `r-faab97-a-foundation-checks.md`, 2026-10-03. This was a read-only pass.

- **What I read:** `src/onebigmap/`, `tests/`, `docs/interface-spec.md` (Conventions, Parcel, port, LayerAnswer, Verdicts, ε band, Layer kinds and registry, Threshold, Projection, HTTP, Cache, Region), `docs/implementation-plan.md` (grep only), `pyproject.toml`, `uv tree`, and the stack-notes `README.md` and `uv.md`.
- **What I ran:** three throwaway behavior checks via `uv run python -` from stdin, quoted where they're used.
- **Nothing edited.**

Spec line numbers are as of `5a0443e`.

---

## C1. Verdict ordering (F5)

### In the code and tests

Nothing calls `sorted()`, `.sort()`, `min()`, `max()`, `<` or `>` on a `Verdict`. I searched `src/` and `tests/` for each. Three things depend on ordering anyway:

| Where | What depends on order |
|---|---|
| `src/onebigmap/contract/enums.py:6-16` | Member order. The docstring says "Members are in the spec's order." |
| `src/onebigmap/contract/dossier.py:31` | `count_verdicts` builds `dict.fromkeys(Verdict, 0)`, so the key order of `verdict_counts`, and of the JSON object it dumps to, is the enum's definition order. |
| `src/onebigmap/contract/dossier.py:19` | `RANKED_VERDICTS = (Verdict.FAIL, Verdict.FLAG, Verdict.PASS)`. The ranking is this tuple. `worst_of` (line 26) and `_ranked` (line 38) only test membership and never compare values. |
| `tests/contract/test_dossier.py:9-12, 79, 94` | `ALL_EIGHT` pins the definition order, for `count_verdicts([])` and for the dumped `verdict_counts` keys. |
| `tests/contract/test_dossier.py:62-75` | `worst_of` cases: the ranking, not ordering. |

**Hazard for F5.** `Verdict` is a `StrEnum`, so `<`, `sorted()`, `min()` and `max()` all compare the strings alphabetically. I checked:

```
sorted(Verdict) → ['fail', 'flag', 'info', 'not_applicable', 'not_evaluated', 'pass', 'unavailable', 'unknown']
max([PASS, FLAG, FAIL]) → 'pass'        min(...) → 'fail'
FAIL < PASS → True                      FLAG < FAIL → False
```

`min()` happens to return the worst of the three, but only by alphabet. `max()` over all eight would return `unknown`. Nothing stops a later leg from writing `max(verdicts)` or `sorted(answers, key=lambda a: a.verdict)`, and nothing would warn that it's alphabetical.

### What the spec says

The spec defines a ranking for three verdicts only. The order of the full eight carries no stated meaning:

- **Ranking**, line 412: "`worst_verdict` ranks `fail` over `flag` over `pass` and ignores the other five."
- **Same three**, line 757: `worst_verdict_by_layer` is "worst of `pass`, `flag`, `fail`".
- **The Verdicts table** (lines 399–410) lists the eight as pass, flag, fail, info, unknown, unavailable, not_evaluated, not_applicable. No line says that order means severity or display order.
- **The Dossier example** (lines 726–729) lists `verdict_counts` keys in that same order. Lines 741 and 747 require "all eight verdicts" but say nothing about order.
- **Nothing else.** I searched the Projection, HTTP and implementation-plan text: no rows, columns or output are ordered by verdict.

---

## C2. Statistic and unit pairing (D5)

### What the code enforces

`LayerAnswer` (`src/onebigmap/contract/answer.py:57-75`) holds both fields, and is the only model that does. It checks each field against `value`, never against each other:

```python
if (self.units is not None) != is_numeric(self.value):          # line 61
if (self.statistic is None) != (self.value is None):            # line 63
```

Nothing checks which statistic goes with which unit. For example, `value: 2.3, units: "percent", statistic: "categorical"` passes. So would `units: "usd", statistic: "fraction"`, or a string value with `statistic: "mean"`.

### Combinations the spec uses or implies

| Layer | `statistic` | `units` | Spec line |
|---|---|---|---|
| `ownership` | `categorical` | null (string value) | 562, 380 |
| `owner_portfolio` | `sum` | `acres` | 571 |
| `comps` | `median` | `usd_per_acre` | 585 |
| `slope` | `mean` | `percent` | 597. The layer section names no unit; the example at 319–322 gives `percent`. |
| `flood` | `fraction` | not stated; implied `fraction` | 607 |
| `wetlands` | `fraction` | not stated; implied `fraction` | 614 |
| `land_status` | `categorical` | null (category string) | 638, 380 |
| `hydrology` | `min` | `m` | 659 |
| `transmission` | `min` | `m` | 669 |
| `species`, `permits` | null | null (value null) | 678, 683 |
| A proximity layer that finds nothing | null | null | 343 ("Null … when a proximity layer finds nothing"), plus the G6 two-way rules |

The one pairing rule the spec states is line 380: "Categorical and boolean values have `units: null`." The code enforces it indirectly: a string or bool value must have null units. It doesn't tie the statistic name to the value's type.

Enum members no layer uses:
- **statistic:** `max`, `count`, `boolean`
- **unit:** `usd`, `count`

---

## C3. Parcel identity (D2)

| Place | Identity | Reference |
|---|---|---|
| **Spec, Parcel identity** | pair | 45–48: "An APN … collides across counties. The key is the pair. `parcel_id = (county_fips, apn_normalized)`" |
| **Spec, same section** | **APN only, as written** | 59: "Joins and cache keys use `apn_normalized`. Display uses `apn_raw`." Taken literally, this contradicts 45–48 and the Cache section. Probably it means "the normalized form, not the raw one", but it doesn't say so. |
| Spec, region `apn_pattern` | APN only; the pattern is per region | 61, 849. A region can list several counties (`counties: [...]`, 845), but it has one pattern. |
| `ParcelId` | pair | `contract/parcel.py:19-23` |
| `Parcel` | pair | `contract/parcel.py:51-52`; `parcel_id` property, 72–73 |
| `LayerAnswer.parcel_id` | pair | `contract/answer.py:36`; spec 341 |
| `Dossier`: answer-to-parcel check and one-per-(layer, parcel) | pair | `contract/dossier.py:101, 104, 106` |
| Parcel port `get_by_id` | pair (two arguments) | `parcels/base.py:40`; spec 181 |
| Port `get_by_owner`, `get_by_deed`, `get_recent_sales` | county plus another key; returns Parcels, which carry the pair | `parcels/base.py:46, 48, 52` |
| Cache, layer answers | pair (`parcel_id` in the key) | spec 766 |
| Cache, Parcels | pair, plus `parcel_source` | spec 777 |
| Pre-warm CLI | **APN only**, with the county implied by `--region` | spec 789: `--region maricopa-az … --apn 503-85-011`. Ambiguous for a region with more than one county. |
| `GET /dossier`, `/export` | pair: one `county`, many `apn` | spec 1006, 1008 ("all in `county`") |
| `GET /portfolio` | county plus owner; `blocks` are `{acres, apns}`, **APN only** | spec 1007 |
| `GET /parcels` features | pair (`county_fips`, `apn_raw`, `apn_normalized`) | spec 1009 |
| Error body `missing_apns` | **APN only**, with the county in `message` | spec 1020 |
| `owner_portfolio` documented keys `matched_apns`, `candidates[].apn_raw` | **APN only**; the query is per county | spec 573 |
| `comps` keys | deed id only; no parcel identity | spec 588 |
| CSV projection | **APN only** (`header: APN, from: parcel.apn_raw`); there's no county column. One request is one county, but a CSV joined across requests loses the county. | spec 955 |
| Maricopa adapter `get_by_id` | APN only upstream (`where=APN=…`); the county is fixed by the adapter | spec 219, 232 |
| Regrid adapter | pair; `geoid` must agree with the region's county | spec 284–286 |
| Deferred: town-assessed states | a **third** part | spec 1032 |
| Test fixtures | pair | `tests/contract/conftest.py:20-21, 55`; `test_dossier.py:159, 169, 171, 195` |
| Implementation plan | none stated | grep for apn, county, parcel_id: only "Their counties" (106) and per-county region files (132) |
| File or directory names | none | No code or spec path is built from a parcel id. `tests/fixtures/` doesn't exist yet. |

**Gap in the tests.** No test has two parcels with the **same** APN in **different** counties. Every multi-parcel test varies the APN within `04013`. So nothing tests the very collision the pair exists for. A test with `("04013", "50385011")` and `("04021", "50385011")` in one Dossier would pin it.

---

## C4. NumPy exposure (F7, D10)

### Is NumPy a dependency?

Not today. `pyproject.toml` declares `pydantic` and dev `pytest` only, and `uv tree` resolves 12 packages with no `numpy`. It's planned, though:

- README line 35, Stack: "Raster statistics | ImageServer `exportImage`, rasterio, NumPy"
- ADR-003: `rasterio` for `slope`. rasterio depends on numpy.
- Spec 593–598: slope uses Horn's method over the exported grid.

So `slope` brings NumPy in, directly or through rasterio.

### Paths to `format_number` that skip the models

1. **Rule text.** This is the main path. Spec 933: "Each layer renders the comparison that decided its verdict as `<metric> <value> <op> <key> <threshold>` … Numbers follow Number formats." The layer renders `rule` before it builds the `LayerAnswer`, because `rule` is a field of that answer. So `slope`'s mean, computed by NumPy, reaches `format_number` raw. The renderer is leg e's ("rule text … on leg a's number formats"); no code exists yet.
2. **Thresholds** reach the same renderer from the threshold loader (leg d), not from a contract model. YAML gives Python `int` and `float`, so they're safe.
3. **CSV cells** (spec 987–995) read from the assembled Dossier, so they pass through a model first.

### What a NumPy scalar does

I simulated these with a `float` subclass whose `repr` is NumPy 2's `np.float64(x)`, because NumPy isn't installed:

| Case | Result |
|---|---|
| `format_number(np.float64(2.25), "percent")` | `decimal.InvalidOperation`. `isinstance(x, float)` passes (`formats.py:33`), but `Decimal(repr(value))` (`formats.py:41`) can't parse `'np.float64(2.25)'`. |
| The same value through a strict `LayerAnswer` | It comes out a plain `float`, in `value` and in `detail`. So a model *does* clean a `float64` up. |

Not checked, because NumPy isn't installed: `np.float32` and `np.int64` aren't subclasses of `float` or `int`. I'd expect `format_number` to raise `TypeError` and strict Pydantic to reject them. Verify once NumPy is in.

---

## C5. Rule text at thresholds (D1)

None of this exists in code yet; the renderer is leg e's. The only rule strings in the repo are the spec example in `tests/contract/conftest.py` and the spec itself. The specified templates, from the verdict rules (spec 562–683) and the metric table (935–945):

| Layer | Metric | Operators against which threshold | Unit, format |
|---|---|---|---|
| `owner_portfolio` | `block_acres` | `>=` `pass_min_block_acres`, `>=` `flag_min_block_acres`, else `<` | acres, 1 dp |
| `slope` | `mean_slope_pct` | `<=` `pass_max_pct`, `<=` `flag_max_pct`, else `>` | percent, 1 dp. Example 933: `mean_slope_pct 2.3 <= pass_max_pct 5.0` |
| `flood` | `sfha_fraction` | `==` constant `0` (pass); `>` 0 and `<=` `flag_max_fraction` (flag); `>` `flag_max_fraction` (fail) | fraction, 3 dp. Examples 933: `sfha_fraction 0.000 == 0`, and the ε form `[0.000, 0.106] at ε 30.4 m spans 0, flag_max_fraction 0.020` |
| `flood` (unknown) | `undetermined_fraction` | `>` `max_undetermined_fraction` | fraction, 3 dp |
| `wetlands` | `wetland_fraction` | the same three as flood's `sfha_fraction` | fraction, 3 dp |
| `land_status` | `<category>_fraction` | `>` `min_fraction` (fail or flag, by list), else pass | fraction, 3 dp |
| `hydrology` | `flagged_flowline_distance_m` | `==` constant `0` (flag), else `>` 0 (pass) | m, 1 dp |
| `transmission` | `qualifying_line_distance_m` | `<=` `pass_max_m`, `<=` `flag_max_m`, else `>` | m, 1 dp |
| `ownership`, `comps` | none (`info`) | | |
| `species`, `permits` | none (stubs) | | |

**The display-rounding cases D1 is probably about.** The format has fewer decimals than the measurement, so the rendered text can contradict the verdict:

- slope 5.04: `fail`/`flag` side, yet renders `mean_slope_pct 5.0 > pass_max_pct 5.0`.
- flood share 0.0004, which is 65 m² on 40 acres, so above the 1 m² floor: verdict `flag`, yet renders `sfha_fraction 0.000 > 0`.
- hydrology distance 0.04 m: `pass`, yet renders `flagged_flowline_distance_m 0.0 > 0`.

Every row in the table can do this at its threshold.

**`min_voltage_kv` is never rendered.** Spec line 39, which we added for G1, says kV formats "the `min_voltage_kv` rule text". No specified template renders it: transmission's rule metric is the distance, and `min_voltage_kv` only filters which lines qualify (667). `line_voltage_kv` is a `detail` key (674) that the projection doesn't export. So the `kV` row and `formats.KV` have no consumer in the spec as written.

---

## C6. `name@version` grammar (D9)

### What the spec gives

No grammar. Only the placeholder and examples:

- the placeholder, at 102 (`source_name`), 347 and 739 (`threshold_set`), and 773 (`parcel_source`)
- examples: `owner-norm@1` (93, 129), `solar-utility-scale@0.4.0` (320, 724)
- `maricopa@1` appears in no spec text. It came from the 2026-10-02 review notes and is in our fixture (`conftest.py:45`).

Nearby facts:
- The threshold file's `name` and `version` are separate YAML keys (`name: solar-utility-scale`, `version: 0.4.0`, 871–872), so the loader builds the joined string.
- `ParcelSource.version` is just "changes when the field mapping changes" (178).

### What the code enforces

`fields.py:43-45`: `^[a-z0-9][a-z0-9-]*@[A-Za-z0-9.\-]+$`

Since the spec has no grammar, nothing is "spec accepts, regex rejects" by rule. These are the cases where the regex is stricter or looser than intent:

| String | Regex | Note |
|---|---|---|
| `owner-norm@1`, `maricopa@1`, `solar-utility-scale@0.4.0` | accepts | the examples (`test_fields.py`) |
| `owner_norm@1`, `solar_utility@1` | **rejects** | Underscores. Layer keys use them (`owner_portfolio`, `land_status`), so a name copied from a layer key would fail. |
| `Solar-Utility@1` | **rejects** | uppercase name |
| `maricopa@1.0.0+build.5`, `maricopa@1.0.0_rc1` | **rejects** | semver build metadata (`+`), underscores in a version |
| `maricopa@2026-10-01` | accepts | a date as version |
| `maricopa-@1`, `a--b@1` | accepts | trailing or doubled hyphen in the name |
| `maricopa@.`, `maricopa@-`, `maricopa@...` | **accepts** | A version of punctuation only. Probably unintended. |
| `0@0` | accepts | an all-digit name |

**Timing risk.** If leg d's threshold loader doesn't check `name` and `version` against this same pattern, a bad name (say `solar_pv`) passes loading and fails later, when the first `LayerAnswer` is built with `threshold_set`. That's mid-dossier, not at startup.

---

## C7. Unit member names (F6)

**The spec names only values.** Every reference is a backticked value: `percent`, `fraction`, `m`, `acres`, `usd`, `usd_per_acre`, `count` in the Units table (370–378), Number formats (28–36) and the layer sections. A search for `Unit.`, `Verdict.` or `Statistic.` finds nothing. The only bare `M` is in "Adapters drop Z and M" (88), which is the GeoJSON measure coordinate, not a unit.

Member names come from the code alone (`enums.py`). `Unit.M` and `Unit.USD_PER_ACRE` are used in `formats.py:15-22` and in `tests/contract/test_formats.py`.

---

## C8. Empty strings in fixtures (F2)

There are no sample data files: no `config/`, and no `tests/fixtures/`. `data/` holds only the snapshot README and metadata XML. Every `""` given to a contract model is in a test, listed below. The shared fixtures in `tests/contract/conftest.py` contain no `""`.

**Tests that expect a rejection:**

| File:line | Field |
|---|---|
| `test_answer.py:68` | `value: ""` |
| `test_answer.py:202` | `layer`, `question`, `rule`, `source`, `method` set to `""` |
| `test_answer.py:207` | `caveats: [""]` |
| `test_dossier.py:223` | `worst_verdict_by_layer: {"": "pass"}` (empty layer key) |
| `test_fields.py:87` | `NameAtVersion` `""` |
| `test_fields.py:97` | `NonEmptyStr` `""` |
| `test_parcel.py:80` | `apn_normalized: ""` |
| `test_parcel.py:107` | `apn_raw`, `owner_name_raw`, `owner_name_normalized`, `jurisdiction`, `zoning`, `plss`, `last_sale_deed_id` set to `""` |

**Tests that expect `""` to be accepted, both on purpose:**

| File:line | Why it's allowed |
|---|---|
| `test_answer.py:212-214` | `detail["note"] = ""`. `detail` extras are free-form. |
| `test_parcel.py:254-257` and `:260` | `MailAddress` parts `""` or whitespace become null, and an all-null address becomes null. |

`test_formats.py:51` passes `""` as a **unit** to `format_number`. That's not a model.

---

## Also noticed

Reported only; I haven't acted on any of these.

1. **Whitespace-only strings get through.** `NonEmptyStr` is `min_length=1` (`fields.py:37`), so `"   "` is accepted. I checked: a `LayerAnswer` with `layer: "   "` validates. The Conventions rule says "never `""`". Whether a blank counts as `""` is for F2 or a D to decide.
2. **CSV numbers in `detail` have no unit.** Projection cells format numbers "Per Number formats" (993), and the formats are keyed by unit. `LayerAnswer.value` has `units`, but `detail` values and Parcel fields don't: `owner_portfolio.detail.matched_acres`, `comps.detail.subject_sale.usd_per_acre`, `parcel.computed_acres`. The CSV writer has no unit to format them by, unless it infers one from the key name. That's a spec gap for [s-8fc4a3].
3. **`kV` has no consumer** (C5). The spec line and `formats.KV` describe a use the templates don't have.
4. **Spec 59 contradicts 45–48** on the cache key (C3).
5. **The pre-warm CLI** takes APNs without a county (spec 789). That's ambiguous for a multi-county region.
6. **`74bdea6` committed `pyproject.toml` and `uv.lock` together.** stack-notes `uv.md`, "Declare and resolve in separate commits", says to split them. The leg-a plan put both in 1a and I didn't catch it. The scaffold is generated, so the history loses little, but later `uv add` commits should follow the note.
7. **`h-ba9546` extends an existing note.** `uv.md`'s "Pin the interpreter before the first sync" note is close to it. When this is written up, extend that note rather than adding a separate one: pinning isn't enough when the system Python has the same minor version.
8. **No test for the cross-county APN collision** (C3).
