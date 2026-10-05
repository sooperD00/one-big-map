# Spec decisions: contract package review (faab97 leg a)

From the 2026-10-03 review of `src/onebigmap/contract/`, updated with the check answers in `a-faab97-a-foundation-checks.md` (C1–C8). Each item is a question the spec doesn't answer yet. Spec line numbers are as of `5a0443e`.

**How to use this:** Decide each item, record the decision in `docs/interface-spec.md` and the reasoning in `docs/design.md`, then have the coding agent implement from the spec.

Items are ranked by the cost of deciding late. Each one names the leg or sprint that will bake it in.

## D1. Rule text at the threshold

**Decide before:** leg e (the rule text renderer)

**Today:** Rules compare values at full precision. Rule text renders values through Number formats, which have fewer decimals than the measurements (spec 933).

**Problem:** The rendered text can contradict the verdict. Every threshold row in the spec can do this (C5). Real cases:
- Slope `5.04` fails `pass_max_pct`, yet renders `mean_slope_pct 5.0 > pass_max_pct 5.0`.
- A flood share of `0.0004` (65 m² on 40 acres, above the 1 m² floor) flags, yet renders `sfha_fraction 0.000 > 0`.
- A flowline `0.04` m away passes, yet renders `flagged_flowline_distance_m 0.0 > 0`.

**Question:** How should rule text read when the rounded value ties the threshold?

| Option | Good at | Bad at |
|---|---|---|
| Leave it | No code | Self-contradicting text at the boundary, in front of the reader who matters most |
| Evaluate rules on rounded values | Text and verdict always agree; one line of code | Display precision now decides verdicts; changing a format can flip a result |
| Tie wording ("just above 5.0") | Readable and honest | Wording logic per operator; vague about the margin |
| Extra digits on a tie ("5.04 > 5.0") | Text stays exact | Decimal places vary across the output; more renderer code |

## D2. Parcel identity: close the APN-only gaps

**Decide before:** `[s-2dd81c]` (dossier and cache) and `[s-8fc4a3]` (HTTP API and CSV export)

**Today:** The spec says the key is the pair `(county_fips, apn_normalized)` (45–48). The models, ports, cache keys and Dossier checks all use the pair (C3). A few places still carry the APN alone.

**Decide each spot:**

| Spot | Today | Options |
|---|---|---|
| Spec line 59 | "Joins and cache keys use `apn_normalized`." Read literally, that's APN-only and contradicts 45–48 and the Cache section. | Reword: "use `apn_normalized`, never `apn_raw`, as the APN half of the pair" |
| CSV projection (955) | APN column only, no county. One request is one county, but CSVs joined across requests lose it. | Always add a county column / add it only for multi-county regions / leave it |
| Pre-warm CLI (789) | `--region` plus `--apn`; the county is implied. Ambiguous for a region with several counties. | Add `--county` / allow only single-county regions / accept `county:apn` |
| `GET /portfolio` `blocks` (1007), error `missing_apns` (1020), `owner_portfolio` detail keys (573) | APN-only, scoped by the request's county | Keep and document the scoping / carry the pair |
| Region `apn_pattern` (61, 849) | One pattern per region, though a region can list several counties (845) | Keep / one pattern per county |

## D3. Units for CSV `detail` numbers

**Decide before:** `[s-8fc4a3]` (CSV export)

**Today:** Projection cells format numbers "per Number formats" (993), and the formats are keyed by unit. `LayerAnswer.value` carries `units`, but `detail` values and Parcel fields don't: `owner_portfolio.detail.matched_acres`, `comps.detail.subject_sale.usd_per_acre`, `parcel.computed_acres`. The CSV writer has nothing to format them by.

**Question:** Where does an exported number's unit come from?

| Option | Good at | Bad at |
|---|---|---|
| Export these numbers unformatted, at full precision | No unit needed | Inconsistent with `value` cells; long decimals in the CSV |
| Infer the unit from a key-name suffix (`_acres`, `_m`, `_usd_per_acre`, `_fraction`) | No schema change; most names already follow it | A naming convention becomes load-bearing; a misnamed key formats silently wrong |
| Declare the unit per exported column in the projection table | Explicit, and it lives where the CSV is defined | One more column to keep in step |
| Carry units inside `detail` values (`{"value": 12.3, "units": "acres"}`) | Self-describing everywhere | Heavier `detail` shape; contract change |

## D4. Legal statistic/unit pairs

**Today:** `LayerAnswer` checks `units` and `statistic` against `value`, never against each other (`answer.py:57-75`). `value 2.3, units percent, statistic categorical` passes. The only pairing rule the spec states is line 380: "Categorical and boolean values have `units: null`."

**Spec gaps:** Flood and wetlands never state their unit (implied `fraction`). Slope's `percent` appears only in an example (319–322), not in the layer section.

**Draft pairing table** (from C2):

| Layer | `statistic` | `units` |
|---|---|---|
| `ownership`, `land_status` | `categorical` | null |
| `owner_portfolio` | `sum` | `acres` |
| `comps` | `median` | `usd_per_acre` |
| `slope` | `mean` | `percent` |
| `flood`, `wetlands` | `fraction` | `fraction` (implied) |
| `hydrology`, `transmission` | `min` | `m` |
| `species`, `permits`, a proximity layer that finds nothing | null | null |

**Question:** How are pairs kept legal? Also: state the unit in every layer section.

| Option | Good at | Bad at |
|---|---|---|
| No validation | No code | Nonsense pairs pass the contract |
| Pairing table in the spec, enforced by a validator on `LayerAnswer` | Explicit, testable, documented | One more table to maintain as layers grow |
| Each layer declares its statistic and unit in the registry, and answers take them from there | Can't be wrong; each layer has exactly one pair anyway | The registry becomes part of the contract |

## D5. Unused `Statistic` and `Unit` members

**Today:** No layer uses statistics `max`, `count` or `boolean`, or units `usd` or `count` (C2). Partial coverage (flood, wetlands, land status) is already a fraction against a threshold, so "when is a parcel *in* a layer?" is answered by the spec, and `BOOLEAN` has no user. With `BOOLEAN` unused, `CATEGORICAL` is the only member that names a kind of value instead of an aggregation.

**Question:** Keep the unused members?

| Option | Good at | Bad at |
|---|---|---|
| Keep them all | Ready for future layers | Dead members invite misuse, and still need format entries and tests |
| Drop them until a layer needs one | The enums match the spec exactly | Adding one back later is a contract change |
| Drop them, and also move `CATEGORICAL` to a separate value-kind field | Every field means one thing | A contract change for a single member |

Dropping `usd` and `count` also removes their rows from `_DECIMALS` in `formats.py`.

## D6. Whitespace-only strings

**Today:** `"   "` passes `NonEmptyStr` and the base-model `str_min_length=1` from fix F2. A `LayerAnswer` with `layer: "   "` validates (C8, Also noticed).

**Precedent:** `MailAddress` already turns blank or whitespace parts into null (`test_parcel.py:254-260`).

| Option | Good at | Bad at |
|---|---|---|
| Accept | No change | `"   "` means "absent" in everything but name |
| Reject, with a validator requiring a non-space character | Strict, consistent with the contract's style | Every dirty source must clean values before building models |
| Strip, then check (`str_strip_whitespace=True` in the base model) | One config line; cleans everything | Changes values everywhere, including fields where spacing may matter |
| Clean at ingest, reject in the contract | Contract stays strict; cleaning lives with the source adapter that knows the data; matches `MailAddress` | Two places to look when a value changes |

## D7. Percent and fraction

**Today:** Only slope uses `percent`. Flood, wetlands and land status use `fraction` (C2, C5).

**Reframe:** Slope percent is a gradient (rise over run × 100), not a share of the parcel. The two units never measure the same quantity, so a 100× mix-up needs someone comparing a slope to a coverage share. That makes "keep both" much safer than it first looked.

| Option | Good at | Bad at |
|---|---|---|
| Keep both, and document that `percent` means slope gradient | No change | The name `percent` still invites reuse for shares |
| Rename the value to say what it measures (for example `percent_grade`) | Self-describing; blocks reuse for shares | Contract rename |
| Store fractions only; percent becomes a display choice | One stored scale | Slope as `0.023` reads oddly to anyone who works with slope |

## D8. kV

**Today:** kV has no consumer (C5). Spec line 39 says kV formats "the `min_voltage_kv` rule text," but no template renders it. Transmission's rule metric is the distance, `min_voltage_kv` only filters which lines qualify (667), and `line_voltage_kv` is a `detail` key the projection doesn't export (674).

| Option | Good at | Bad at |
|---|---|---|
| Delete `formats.KV` and spec line 39 | No dead code | Re-add when something needs it |
| Render the filter in transmission's rule text (append `(lines >= <min_voltage_kv> kV)`) | The reader sees which lines counted; kV gets a real consumer | Longer rule text; a template change |
| Export `line_voltage_kv` in the CSV | Voltage visible in the export | Wider CSV; touches the projection |

## Minor

### D9. Verdict display order

**Today:** The spec ranks only `fail` over `flag` over `pass` (412, 757), and nothing says the eight-row Verdicts table order (399–410) means anything. Yet the `verdict_counts` JSON keys follow the enum order (`dossier.py:31`), and tests pin it (`test_dossier.py:9-12`).

**Question:** State in the spec that the Verdicts table order is the display order, matching the tests? Or drop the order pin from the tests?

### D10. `name@version` grammar

**Decide before:** leg d (the threshold loader)

**Today:** The spec gives examples but no grammar (C6). The regex rejects underscores, uppercase names and semver build metadata (`+`). It accepts punctuation-only versions (`maricopa@.`) and trailing or doubled hyphens.

**Watch:** Layer keys use underscores (`owner_portfolio`), so a name copied from a layer key fails.

**Question:** Write the grammar into the spec. Allow underscores? Require the version to start with a letter or digit? Allow `+`? Also decide where it's first checked. If the threshold loader doesn't validate `name` and `version` at startup, a bad name fails mid-dossier, when the first `LayerAnswer` is built.

### D11. NumPy scalars in `format_number`

**Decide before:** the slope layer

**Today:** NumPy isn't installed. It arrives with rasterio for slope (ADR-003). Layers render rule text before building the `LayerAnswer`, so slope's computed mean reaches `format_number` raw (C4). Fix F7 handles `np.float64`. But DEM rasters are often float32, and NumPy's mean of a float32 array is an `np.float32`, which isn't a `float` subclass, so the formatter raises `TypeError` in rule text.

| Option | Good at | Bad at |
|---|---|---|
| Layers convert before rendering (`float(x)`) | The formatter stays strict | Every layer must remember; the first one that forgets crashes in rule text |
| The formatter accepts any `numbers.Real` and converts | One place; can't be forgotten | Looser type check; must still reject `bool` explicitly |
| Leg e's shared renderer converts metrics before formatting | One place; the formatter stays strict | Depends on every layer going through that renderer |
