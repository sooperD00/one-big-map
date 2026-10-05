# Spec decisions: answers (faab97 leg a)

Answers to D1–D11 from the 2026-10-03 contract review. Each item gives the decision, the spec text, the design.md reason where there is one, where it gets built, and what was rejected. Spec sections are named rather than numbered, because `5a0443e` isn't on origin.

D3, D4 and D5 are one idea: a number's statistic and unit are declared once, by whatever produces the number. Read them together.

| | Decision | Lands in |
| --- | --- | --- |
| D1 | Add digits when a value would print equal to a threshold it doesn't equal | leg a, leg e |
| D2 | A region is one county. Reword the join bullet, add a County FIPS column, document APN-list scoping | leg d |
| D3 | A unit is declared where its number is defined, and the projection loader looks it up. Integers need no unit | leg a, leg e, leg d, `[s-2dd81c]`, `[s-8fc4a3]` |
| D4 | Each layer declares its statistic and units. The model checks only the rules that hold for every layer | leg a, leg e |
| D5 | Drop unused members. `value` can no longer be a bool | leg a |
| D6 | Reject whitespace-only strings in the contract. Adapters map blank to null | leg a, `[s-8df673]` |
| D7 | Keep `percent`, defined as slope gradient | spec only |
| D8 | Delete kV formatting. Put the voltage filter in `method` | leg a, leg d, `[s-4b092b]` |
| D9 | The Verdicts table order is canonical | spec only |
| D10 | Write the grammar, allow underscores, check names when files load | leg a, leg d, `[s-8df673]` |
| D11 | `detail` holds JSON values only. NumPy stays inside the raster kind | leg a, `[s-4b092b]` |

---

## D1. Rule text at the threshold

**Decision.** Add digits on a tie. The trigger is a value printing equal to a threshold it doesn't equal.

**Spec.** Add to Number formats:

> - In `rule` text, a value never renders equal to a threshold it doesn't equal. A threshold here is any threshold in the layer's verdict rule, printed or not, including a constant `0`. When a value would, every value and threshold in the string gains decimals together, one at a time, until none does. ε and constants keep their own formats. CSV cells keep the fixed formats.

**design.md**, in *Why `rule` is a string*:

> Rounding never reverses an order. It can only make two different numbers print the same, so rule text adds digits exactly when that happens. Verdicts stay on full precision. Evaluated on rounded values, a flood share under 0.0005 (up to 0.32 acres of a 640-acre section) would print `0.000` and pass `== 0`, and a change to a display format could change a verdict without a new threshold version.

**Build.** Leg a: `format_number` takes an optional decimals override. Leg e: the renderer widens. The loop always ends, because two different floats never share a shortest `repr`.

**Tests** (leg e):

| Input | Renders |
| --- | --- |
| slope 5.04 against 5 | `mean_slope_pct 5.04 > pass_max_pct 5.00` |
| flood 0.0004 against constant 0 | `sfha_fraction 0.0004 > 0` |
| hydrology 0.04 m against constant 0 | `flagged_flowline_distance_m 0.04 > 0` |
| flood 0.0196 against 0.02 | `sfha_fraction 0.0196 <= flag_max_fraction 0.0200` |
| flood exactly 0.02 against 0.02 | `sfha_fraction 0.020 <= flag_max_fraction 0.020` (no change) |
| interval [0.0004, 0.106] | `sfha_fraction [0.0004, 0.1060] at ε 30.4 m spans flag_max_fraction 0.0200` (0 isn't printed, but it is a rule threshold) |
| leg e's three spec examples | Unchanged |

**Rejected.**
- *Evaluate on rounded values*: see the design note.
- *"just above"*: it hides the number, and "just" would need a threshold of its own.
- *Leave it*: the reader who matters most sees the contradiction.

The review's concern that decimal places vary across the output applies only to rule text, and only at a false tie.

## D2. Parcel identity: close the APN-only gaps

**Decision.**
1. Reword the join bullet.
2. **A region is one county.** Replace `counties: ["04013"]` with `county_fips: "04013"`. design.md already says this ("Everything that changes between counties lives in one file", "County two is a new region file"), and Option C plans one region file per county. The list contradicts both. One county per region also settles `apn_pattern` (one county, one pattern) and pre-warm (`--region` now names exactly one county), so neither needs its own fix.
3. Add a County FIPS column to the projection. It's one config line.
4. Keep the APN-only lists, and state their scope.

This lands in **leg d**, earlier than the review estimated, because leg d builds the region loader.

**Spec.**
- Parcel identity: replace the join bullet with *"`apn_normalized` is the APN half of every join and cache key, never `apn_raw`. Display uses `apn_raw`."*
- Parcel identity, new bullet: *"Every route and CLI command works in one county. An APN list in a response (`blocks[].apns`, `missing_apns`, `owner_portfolio`'s `matched_apns` and `candidates`) belongs to that county."*
- Region file format: `county_fips: "04013"` replaces `counties`. *"No two region files name the same county."* *"`parcel_source` names an adapter whose `coverage` includes the county."*
- Column projection example, after APN: `- { header: County FIPS, from: parcel.county_fips }`

**design.md**, in *Why a region file*:

> A region is one county. APN formats, parcel accuracy and data terms all change at the county line, so a file holding two counties would need exceptions inside it.

**Watch** (leg d): when Excel opens a CSV, it shows `04013` as `4013`. That's display only. The file holds `04013`.

**Rejected.**
- *`--county` or `county:apn` on pre-warm*: not needed once a region is a county.
- *A pattern per county*: same reason.
- *The pair in every APN list*: heavier payloads for a scope the request already fixes.

## D3. Units for CSV `detail` numbers

**Decision.** A number's unit is declared where the number is defined, and the projection loader looks it up at startup.
- Parcel: `computed_acres` and `assessor_acres` declare `acres`.
- Layer `value`: the layer's declared `units` (D4).
- `detail`: a float key declares a unit next to its type, where one applies.
- Integers render as digits and need no unit. That covers every count, `last_sale_price` and `lookback_years`.
- The projection loader stops startup on an exported float path with no unit. A key like `line_voltage_kv` can stay unitless until someone exports it.

**Spec.**
- Number formats, new bullets:
  > - An integer renders as its digits.
  > - A float renders by its unit. Parcel fields declare theirs in the Parcel table, `value` takes its layer's `units`, and each `detail` key declares its unit in its layer's Documented keys. The projection loader looks up the unit of every exported float path at startup. A float path with no unit stops startup.
- Parcel table: add `acres` to the notes for `computed_acres` and `assessor_acres`.
- Documented keys: add a unit to each float key where one applies, for example `matched_acres` (float, acres) and `subject_sale.usd_per_acre` (float, usd_per_acre).

**design.md**, in *How the column set gets corrected*:

> Each number's unit is declared by the code that produces it, so a column an analyst adds is formatted from a declared fact, not from its name.

**Build.**
- `Annotated[float, Unit.ACRES]` on the Parcel model (leg a) and in documented-key types (leg e and each layer sprint).
- The projection loader already walks these types to check paths. Reading the unit is the same walk: `parcel.*` in leg d, layer paths in `[s-2dd81c]`.
- The CSV writer uses the resolved unit (`[s-8fc4a3]`).

**Rejected.**
- *Export at full precision*: inconsistent with `value` cells, and puts `0.030000000000000002` in a spreadsheet.
- *Infer from key-name suffixes*: `last_sale_price` and `max_slope_pct` already break the convention, and a misnamed key formats wrong without anyone noticing.
- *Declare in the projection*: a second copy of a fact the layer owns, written by an analyst, and silently wrong when it's wrong.
- *Units inside `detail` values*: a contract change for every layer and every reader.

## D4. Legal statistic/unit pairs

**Decision.** Each layer declares its one `(statistic, units)` pair, and its answers take them from the layer. The model enforces only the rules that hold for every layer.

**Spec.**
- Layer registry table: add `Statistic` and `Units` columns with the review's draft table values.
- Layer sections: state the unit in each. Flood and wetlands get `units fraction`. Slope gets `units percent`, written into the section rather than only the example.
- Layer protocol: add `statistic: Statistic | None` and `units: Unit | None`.
- LayerAnswer: *"A non-null `value` carries its layer's `statistic` and `units`. A null `value` has both null."*

**Build.**
- Leg a model rules:
  - A number `value` has a numeric statistic (`mean`, `median`, `min`, `sum`, `fraction`) and non-null `units`.
  - A string `value` has `categorical` and null `units`.
  - A null `value` has both null.
- Leg e: the kinds fill `statistic` and `units` from the layer. One parametrized test checks each layer's declared pair against the spec table.

**Rejected.**
- *No validation*: nonsense pairs pass.
- *A pairing table in a validator*: a second copy of the registry inside the model, which would have to change with every new layer.

The review's concern that "the registry becomes part of the contract" doesn't apply: the Layer registry is already a spec section.

## D5. Unused `Statistic` and `Unit` members

**Decision.** Drop them until a layer needs one. Keep `CATEGORICAL`.
- `Statistic`: drop `max`, `count`, `boolean`. Keep `mean`, `median`, `min`, `sum`, `fraction`, `categorical`.
- `Unit`: drop `usd`, `count`. Keep `percent`, `fraction`, `m`, `acres`, `usd_per_acre`.
- `formats.py` and Number formats: drop the `usd`, `count` and kV rows (kV per D8). Integers render as digits (D3).
- **Consequence:** with `boolean` gone, `value` can't be a bool. Its type becomes number, string or null. A strict `float | int | str | None` rejects `true` (checked on Pydantic 2.13). The `value` half of leg a's bool-is-int Watch goes away. The Watch still applies anywhere else a bool meets a number.

**Why dropping is the safe direction.** Adding an enum member later keeps every stored record valid. Removing one breaks stored records, so the time to remove a member is before anything is stored.

**Rejected.**
- *Keep them all*: dead members need formats and tests, and they invite misuse.
- *A separate value-kind field*: the JSON type of `value` already says what kind it is.

## D6. Whitespace-only strings

**Decision.** Clean at ingest, and reject in the contract.

**Spec.**
- Conventions, Absent values: *"`null`. Never `""`, never whitespace only, never `0`."*
- Conventions, new row: *"Blank: empty or whitespace only. Field mappings that say 'blank' mean this."*
- Parcel Rules: *"Adapters map a blank source value to null on every nullable field. A record with a blank required field is logged and skipped, like an APN mismatch."*

**Build.**
- Leg a: type contract strings as `NonEmptyStr = Annotated[str, StringConstraints(pattern=r"\S")]`. On Pydantic 2.13 it rejects `""` and `"   "` and accepts `" a "`.
- `detail` is exempt, as before. MailAddress keeps its own whitespace rule.
- `[s-8df673]`: blank-to-null in the Maricopa mapping, with a `"   "` fixture value.

**Rejected.**
- *Accept*: `"   "` means "absent" in everything but name.
- *Strip globally*: the spec says `owner_name_raw` is "Unmodified" and `apn_raw` is "as the source displays it". Stripping breaks both rules.
- *Reject without cleaning at ingest*: real Maricopa rows would crash the adapter.

## D7. Percent and fraction

**Decision.** Keep both. Define `percent`.

**Spec.** Units table, the `percent` row: *"Slope gradient: rise ÷ run × 100. Never a share. Shares are `fraction`."*

**Why that's enough.** Under D4, a unit appears only in a layer's declared pair. Reusing `percent` for a share would mean writing it into the Layer registry, where a reviewer sees it.

**Rejected.**
- *Rename to `percent_grade`*: a contract rename to guard against a risk the registry already guards against.
- *Store fractions only*: `0.023` reads wrong to anyone who works with grade, and the thresholds are written as `pass_max_pct: 5`.

## D8. kV

**Decision.** Delete `formats.KV` and the kV row. Put the voltage filter in transmission's `method`, which is where a reader who opens the row already looks.

**Spec.**
- Number formats: drop the kV row.
- LayerAnswer, the `method` row: *"Names every threshold key that selects which features count, with its value."*
- `transmission`: *"**Method.** Names the voltage floor, for example `distance in EPSG:26949 to the nearest line of 115 kV or more`."*
- `hydrology`: its `method` names `flag_classes` the same way, for example `nearest perennial, intermittent, canal or artificial_path flowline`.
- Threshold file format: `min_voltage_kv` is an integer, and the loader rejects anything else. It prints as digits, with no format.

**design.md**, in *Why `rule` is a string*:

> `rule` is the comparison that decided the verdict. Which features entered the comparison is in `method`. The 115 kV floor decides which lines count, not how far is too far.

**Build.** Leg a: drop `KV`. Leg d: the integer check. `[s-4b092b]`: the method strings, with a test that transmission's `method` contains `115 kV`.

**Rejected.**
- *Filter in the rule text*: it adds a clause that isn't a comparison, and hydrology's class list would need the same treatment.
- *Export `line_voltage_kv`*: a projection change nobody asked for. That's an Option A question.

## D9. Verdict display order

**Decision.** State it, as the canonical order rather than the display order.

**Spec.** Verdicts, after the table: *"The table's order is canonical. `verdict_counts` lists its keys in this order."*

**Why.** A stable key order keeps recorded fixtures and the round-trip test byte-for-byte stable. How the viewer orders verdicts on screen stays the viewer's choice.

**Rejected.**
- *Drop the pin*: key order would follow implementation details, and fixtures would churn.

## D10. `name@version` grammar

**Decision.** Write the grammar into the spec.
- Allow underscores. The adapter key `maricopa_bulk` and layer keys like `owner_portfolio` use them. Today's regex would reject `maricopa_bulk@1` as a `source_name`.
- Names are lowercase.
- A version starts and ends with a letter or digit, and allows `+` for build data such as a snapshot hash.
- Check names when files load and adapters register, so a bad name stops startup and never fails mid-dossier.

**Spec.** Conventions, new row:

> | `name@version` | Name: lowercase letters and digits, words joined by a single `-` or `_`. Version: letters and digits, parts joined by a single `.`, `-` or `+`. Checked when a file loads or an adapter registers |

```
^[a-z0-9]+(?:[-_][a-z0-9]+)*@[A-Za-z0-9]+(?:[.+-][A-Za-z0-9]+)*$
```

Checked: it accepts `solar-utility-scale@0.4.0`, `owner-norm@1`, `maricopa_bulk@1` and `x@1.0.0+ab12`. It rejects `maricopa@.`, `a--b@1`, `a-@1`, `Maricopa@1`, `a@1.` and `a@`.

**Build.**
- Leg a: export the grammar as one constant. Region ids, projection names and layer keys use its name half.
- Leg d: the threshold loader checks `name` and `version` at load.
- `[s-8df673]`: check adapter names at registration.

## D11. NumPy scalars in `format_number`

**Decision.**
- `detail` holds JSON values only.
- The raster kind computes in float64 and hands out Python numbers.
- The formatter stays strict.

**What happens today** (Pydantic 2.13.5, NumPy 2.4):
- `value` is a strict float, and it quietly converts `np.float32(5.04)` to `5.039999961853027`.
- `detail: dict[str, Any]` accepts `np.float32`. Then `model_dump_json` raises `PydanticSerializationError` in the cache write or the HTTP response, far from the layer that caused it.
- `detail: dict[str, JsonValue]` rejects `np.float32`, `np.int64`, `date` and NaN as soon as the answer is built.

**Spec.**
- LayerAnswer, the `detail` row: *"An object of JSON values: null, bool, number, string, and lists and objects of these. Dates are `YYYY-MM-DD` strings."*
- `slope`, Computation: *"The grid is cast to float64 before slope is computed."*

**Build.**
- Leg a: `detail: dict[str, JsonValue]`.
- `[s-973fce]`: comps' `sale_date` inside `sales` and `subject_sale` becomes a string.
- `[s-4b092b]`: cast the grid with `astype(np.float64)`, return `float(...)` and `int(...)`, and test that `value`, `detail` and `rule` hold only Python numbers.
- Formatter: keep F7 and its test. NumPy 2's repr of a float64 is `np.float64(0.15)`, which `Decimal(repr(x))` can't parse without `float(x)` first. Anything else that isn't an `int` or `float` raises `TypeError`, so a missed conversion fails the first slope test.

**Rejected.**
- *The formatter accepts any `numbers.Real`*: it fixes the rule text only, and `detail` would still fail at serialization.
- *Leg e's renderer converts*: the same problem. It fixes one of three places a NumPy number can leave the layer.

---

## Edits by file

**`docs/interface-spec.md`**
- [ ] Conventions: absent values, blank (D6), and the `name@version` row (D10)
- [ ] Number formats: drop the `usd`, `count` and kV rows. Add the integer, float-unit and rule-text bullets (D1, D3, D5, D8)
- [ ] Parcel identity: the join bullet, and the one-county scoping bullet (D2)
- [ ] Parcel table and Rules: acre units, and blank to null at ingest (D3, D6)
- [ ] LayerAnswer:
  - `value` drops bool, and `statistic` drops `max`, `count`, `boolean` (D5)
  - Both are null with a null `value` (D4)
  - `detail` holds JSON values (D11)
  - `method` names its filters (D8)
- [ ] Units table: drop `usd` and `count`, and define `percent` (D5, D7)
- [ ] Verdicts: canonical order (D9)
- [ ] Layer protocol: `statistic`, `units` (D4)
- [ ] Layer registry:
  - Statistic and Units columns, and the unit in each layer section (D4)
  - Units on float keys (D3)
  - Transmission and hydrology `method` (D8)
  - Slope in float64 (D11)
- [ ] Region file format: `county_fips` as a single value (D2)
- [ ] Threshold file format: `min_voltage_kv` is an integer (D8)
- [ ] Column projection example: the County FIPS column (D2)

**`docs/design.md`**
- [ ] *Why `rule` is a string*: the D1 and D8 paragraphs
- [ ] *Why a region file*: the D2 line
- [ ] *How the column set gets corrected*: the D3 line

**Sprint Watches** (for the planning agent)
- [ ] leg d: `county_fips` as a single value; `min_voltage_kv` as an integer; the name grammar at load; the County FIPS column; units for `parcel.*` paths
- [ ] leg e: the widening renderer and its tests; `statistic` and `units` on the protocol; units in documented-key types
- [ ] `[s-8df673]`: blank to null; adapter names at registration
- [ ] `[s-4b092b]`: float64 and conversion to Python numbers; the transmission and hydrology `method` strings
- [ ] `[s-973fce]`: `sale_date` as a string in `detail`
- [ ] `[s-2dd81c]`: units for layer paths
- [ ] `[s-8fc4a3]`: the CSV writer formats by resolved unit, and integers as digits
