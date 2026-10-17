# Engine foundation

**ID**: `[s-faab97]`
**Status**: in progress
**Phase**: Phase 0 — "One Parcel, Every Answer"

Adds the package and everything the adapters and layers import: the contract models, APN and owner normalization, measurement geometry with the ε band, the config loaders, and the layer protocol with the `species` and `permits` stubs.

**Kind:** feature. The import graph orders the commits: contract models, then the pure string and geometry functions, then the config models, then the layer protocol that carries them all.
**Legs:** a contract → b identity → c geometry → d config → e layer protocol, ε verdicts and stubs. Each leg adds one class of thing a red suite can blame: model rules, string rules, geometry, YAML loading, the layer protocol.
**Entry gate:** none. This is the first sprint.

**Why now** Every other Phase 0 sprint imports this one, so nothing else can start until it lands.

**Decision** (2026-10-01): the spec edits this sprint depends on have landed. `stale` is in the spec's [LayerAnswer record](../../interface-spec.md#the-layeranswer-record), with the reason in design.md's [Why two timestamps](../../design.md#why-two-timestamps). The region `bbox` is in [Region file format](../../interface-spec.md#region-file-format), with the reason in [Why a region file](../../design.md#why-a-region-file). The comps sales floor reaches two legs here: `get_recent_sales` takes `min_assessor_acres` in the [Parcel source port](../../interface-spec.md#parcel-source-port) (leg a), and the `comps` thresholds gain `min_parcel_acres` in [Threshold file format](../../interface-spec.md#threshold-file-format) (leg d), with the reason in [Why comps group by deed](../../design.md#why-comps-group-by-deed).

## leg a — package scaffold and contract models (feature) --- done 2026-10-17 (handed off 2026-10-02)

**Done when**
- [x] A clean clone runs `uv sync` and `uv run pytest` green. `.python-version` pins 3.14, `uv python find` resolves a uv-managed interpreter rather than Homebrew's, and `uv.lock` is committed.
      Checked 2026-10-17 with `scripts/clean-clone.sh` on `ff1a65e`: a clone of the last commit ran `uv sync --locked` on uv-managed CPython 3.14.4 (from uv's own Python store, not Homebrew's), and `uv run --locked pytest` gave 495 passed. `.python-version` and `uv.lock` are committed. [s-8d5bb5] runs the same script in CI.
- [x] `.gitignore` covers `.venv/`, `.cache/`, `.env` and Python's caches, so a local `.env` holding `OBM_CONTACT` can't be committed.
- [x] Nothing in the repo sets `PROJ_DATA`, `PROJ_LIB` or `GDAL_DATA` (ADR-003).
- [x] `Parcel`, `MailAddress`, `LayerAnswer`, `Dossier` and the N>1 `aggregate` are Pydantic v2 models whose fields, types and nullability match the spec field for field.
- [x] Every rule the spec states for those objects has a test showing the model reject a record that breaks it. That covers the LayerAnswer table (`stale` only with `from_cache` included), Verdicts, the Parcel object, and Conventions: absent values are `null`, never `""`, and datetimes are UTC ending in `Z`.
- [x] The spec's LayerAnswer example validates and serializes back to equal JSON, and `parcel_id` serializes as `["04013", "50385011"]`.
- [x] `verdict_counts` always lists all eight verdicts, and `worst_verdict` ranks only `fail` over `flag` over `pass`, `null` when none of them is present.
- [x] Each unit in Number formats renders as the spec says, with no thousands separators. The spec's three rounding examples pass, and a value that rounds to zero prints no minus sign.
- [x] Datetimes truncate to whole seconds on input, and `onebigmap.contract.utc_now()` returns an aware UTC datetime already in whole seconds, for leg e's `LayerContext.now`.
- [x] `BBox`, `Page`, `SourceUnavailable` and the `ParcelSource` protocol import from `onebigmap.parcels.port`, with the spec's six method signatures.

**Commits**
| # | | |
|---|---|---|
| 1a | scaffold, by the tools | the maintainer runs `uv init --lib --name onebigmap --python 3.14 --author-from none --no-readme`, then `python-preference` goes into pyproject, then `uv add pydantic` and `uv add --dev pytest`: pyproject, `.python-version`, `uv.lock` |
| 0 | ground truth | after 1a, since `uv python find` needs `.python-version`: `uv --version` and the Python uv resolves for 3.14, recorded in the Landed note |
| 1b | scaffold, by hand | pytest config, `.gitignore`, one smoke test |
| 2 | enums, fields and formats | the spec's enums, the shared field types and `utc_now()`, the number formatter |
| 3 | parcel | `Parcel`, `MailAddress`, parcel identity |
| 4 | layer answer | `LayerAnswer` and its rules |
| 5 | dossier | `Dossier`, the aggregate, verdict counts and worst verdict |
| 6 | parcel port | `BBox`, `Page`, `SourceUnavailable`, `ParcelSource` |

**Watch**
- `value` is a number, string or null; it can't be a bool (D5). Test that `true` is rejected and `"2.3"` stays a string. In Python a `bool` is an `int`, so anywhere else a bool meets a number, don't count `True` as numeric.
- Pin the datetime JSON shape in a test, UTC ending in `Z`, rather than trusting the serializer's default, and reject naive datetimes.
- Python's `format()` rounds half to even, on the binary value, and prints `-0.0`, so it gets all three of the spec's rounding examples wrong. Round the shortest decimal half away from zero, as `Decimal(repr(x))` with `ROUND_HALF_UP` does, and drop the sign from a zero.
- Use a uv-managed Python, never Homebrew's (ADR-003). Homebrew's Python is also 3.14, so `python-preference = "only-managed"` must be in pyproject before `uv add` first creates `.venv`, or the venv is built on Homebrew's interpreter.

**Decisions** (2026-10-02)
- Layout: `onebigmap.contract` holds `enums`, `fields`, `formats`, `geojson`, `parcel`, `answer` and `dossier`, re-exported from the package. The formatter is `format_number`, defined in `contract/formats.py`. The distribution name is `onebigmap`.
- Every model inherits a base with `strict=True`, `extra="forbid"`, `frozen=True` and `allow_inf_nan=False`. JSON read back goes through `model_validate_json`, never `model_validate(json.loads(...))`; `contract/__init__.py` says so, with a test.
- Python is 3.14, not 3.12: the newest release with wheels for the whole geo stack (rasterio, shapely, pyproj, pydantic-core, numpy), checked on macOS arm64 and Linux x86_64. 3.12 has had security fixes only since April 2025.
- `[tool.uv] python-preference = "only-managed"` puts ADR-003's uv-managed Python into config.
- Enums are `StrEnum`. Layer kind and freshness class are leg e's.
- `parcel_id` is a `NamedTuple` `ParcelId`, so it serializes as a two-element array and works as a cache key.
- GeoJSON is hand-typed: closed rings of at least 4 positions, 2D, inside CRS84 bounds. No winding or validity checks; leg c makes geometry valid before measuring.
- `name@version` everywhere follows the grammar in the spec's Conventions (D10), which is not semver.
- A spec "number" keeps int or float as given, so the example's `resolution_m: 10` round-trips as 10.
- `""` is rejected on declared fields. `detail` is free-form and not checked. `MailAddress` normalizes instead of rejecting, per the spec.
- `verdict_counts` and `worst_verdict` are computed fields. On input they may be omitted, and if present must equal the derived values. Two input-only fields (`alias`, `exclude=True`) receive those two keys, and a field validator on each compares the input with the derived value and stores None (D19). A wrap validator can't do the job, because on a strict model it makes JSON input validate as Python (stack-notes, pydantic.md).
- The ranking helper is `worst_of(verdicts)`, beside `count_verdicts(verdicts)`, since `worst_verdict` is the Dossier's field name. Both take verdicts, so leg e and the aggregate can reuse them.
- Optional Parcel fields ("Required: no") default to null and may be omitted. Every LayerAnswer key is required, since the record has no Required column and every layer returns all of it.

**Landed** (2026-10-02)
- **Plan:** one scaffold commit, then contract models in import order, on Python 3.12.
- **Happened:** The scaffold split around the maintainer's uv commands (1a by the tools, 0 recorded, 1b by hand), because generated lockfiles and build-system pins are the tools' to write. Turn 1 caught that 3.12 was inherited, not chosen, and the project moved to 3.14 before any code (78b8084). That made Homebrew's 3.14.8 a candidate interpreter, so `python-preference = "only-managed"` went in before the first `uv add`. Ground truth: uv 0.11.8, CPython 3.14.4 from `~/.local/share/uv/python/cpython-3.14-macos-aarch64-none`, pydantic 2.13.5 (pydantic-core 2.46.5), pytest 9.1.1. Eight spec gaps were settled in the spec before coding (5a0443e). The one surprise was in code: the planned wrap validator for the Dossier's derived fields broke JSON loading, which a probe on a `list[int]` model hadn't shown. The suite is 214 tests across eight files. Every model matches its spec table field for field, checked by a script that parses the tables out of the spec.
- **Lesson:** Probe a library's behavior on the field types the real models use, not on a toy, and stop to ask why an inherited number is what it is. Both the 3.12 pin and the wrap validator looked settled until something asked.

**Follow-up** (2026-10-03, from the contract review; each decision is in the spec)
- [x] D5: Drop `Statistic.MAX`, `Statistic.COUNT` and `Statistic.BOOLEAN`, and `Unit.USD` and `Unit.COUNT`, with their `_DECIMALS` rows and test rows.
- [x] D5: Type `value` as `float | int | NonEmptyStr | None`, so `true` is rejected, and turn the bool-value tests into rejection tests.
- [x] D8: Delete `formats.KV`, its `_DECIMALS` row and its test.
- [x] D6: Make `NonEmptyStr` `Annotated[str, StringConstraints(pattern=r"\S")]` and type every contract string with it. Test that `""` and `"   "` are rejected and `" a "` is accepted. `detail` stays exempt, and `MailAddress` keeps its own whitespace rule.
- [x] D10: Replace the `NameAtVersion` pattern with the spec's `name@version` grammar, exported as one constant, with its name half exported too for region ids, projection names and layer keys. Test the spec's accept and reject lists. Anywhere the constant meets Python's `re`, use `fullmatch`: there `$` also matches before a trailing newline.
- [x] D11: Keep `detail` as `dict[str, JsonValue]`, which it already is, and test that building an answer rejects `np.float32`, `np.int64`, a `date` and NaN in `detail`.
- [x] D4: Enforce in `LayerAnswer`: a number `value` has a statistic of `mean`, `median`, `min`, `sum` or `fraction` and non-null `units`; a string `value` has `categorical` and null `units`; a null `value` has both null. Test each.
- [x] D3: Annotate `computed_acres` and `assessor_acres` as `Annotated[float, Unit.ACRES]`, so leg d's projection loader can read their unit.
- [x] D1: Give `format_number` an optional decimals override for leg e's widening renderer. Test that it replaces the unit's decimals and still rounds half away from zero and drops the sign from zero.

**Follow-up** (2026-10-06, from the answer.py review; D12 to D15 are in the spec)
- [x] D12: Tie `rule` to `verdict` in `LayerAnswer`: present for `pass`, `flag` and `fail`, null for `info`, `unavailable`, `not_evaluated` and `not_applicable`, either for `unknown`. Test each.
- [x] D13: Reject an `unavailable` answer with `from_cache: true`.
- [x] D14: Make `resolution_m` and `positional_error_m` greater than 0 when present, and hold a number `value` to its unit's range: `fraction` from 0 to 1, the other four units not negative. Test each unit.
- [x] D15: Add `layer_version` to `LayerAnswer`, and `threshold_digest` and `region_digest` to `Dossier`. Export the grammar's version half as `VERSION_PATTERN`. Update the spec's two examples and the fixtures, and test that the answer fixture equals the spec's example.
- [x] D16: Move `is_numeric` to `fields.py`, use it in `format_number`, and test it directly, NumPy scalars included.
- [x] Close the test gaps the review's mutation runs found: F11 to F18 in `docs/sprints/reviews/r-faab97-a-foundation-layer-answer.md`.
- [x] Give `tests/contract/test_parcel.py` the `rejects_at` helper, then make `match` required in its `rejects`. 15 calls pass no match today, so each passes for any error at all ([h-648b9a]). `test_dossier.py`'s half is done: F38 in `docs/sprints/reviews/r-faab97-a-foundation-dossier.md`.
      Done 2026-10-17 in `1ba5add`. Of 21 defects planted in the models, four passed the whole suite before; each now fails one test.

**Follow-up** (2026-10-08, from the dossier review; D17 and D18 are in the spec)
- [x] D17: Reject a dossier whose parcels sit in more than one county.
- [x] D18: Reject a parcel that appears twice in `parcels`. No rule holds a layer to one `layer_version` per dossier.
- [x] D19: Check `worst_verdict` and `verdict_counts` on input in two field validators that store nothing, so a dossier loaded from its own dump equals the original. Test that in JSON mode and in Python mode.
- [x] D20: Type `parcels` and `answers` as tuples.
- [x] D21: Filed as [t-056c84]. No code.
- [x] D22: Code outside `onebigmap.contract` imports from the package root only. Add `ContractModel`, `NAME_PATTERN`, `VERSION_PATTERN` and `RANKED_VERDICTS` to `__all__`, import `Parcel` from the root in `parcels/base.py`, and pin both with tests.
- [x] Close the test gaps the review's mutation runs found, name the parcel in the two fit errors, and narrow the output schema of `worst_verdict`: F32 to F38 in `docs/sprints/reviews/r-faab97-a-foundation-dossier.md`.
- [x] D23: A `parcel_id` written as a JSON object stays accepted, and the package docstring says why. No change to `answer.py`.
- [x] Hold every name that outside code imports from the contract's root to `__all__`, and name the three ranked verdicts in every JSON Schema: F43 and F44 in `docs/sprints/reviews/r-faab97-a-foundation-dossier.md`.

**Follow-up** (2026-10-10, from the parcel port review; D24, D27, D30 and D31 are in the spec)
- [x] D24: Type `Page.parcels` as `tuple[Parcel, ...]`.
- [x] D28: Read the port's signatures, attributes, `Page` and `BBox` from the spec's code block in `tests/parcels/test_base.py`, and delete the hand-typed table.
- [x] D29: Hold the Situation table in `base.py`'s docstring to the spec's, with a test.
- [x] D26, D27: Say in `base.py`'s docstring that `limit` is at least 1 and that adapters never subclass `ParcelSource`.
- [x] Close the test gaps the review's mutation runs found, and give `base.py` an `__all__`: F45 to F50 in `docs/sprints/reviews/r-faab97-a-foundation-parcel-port.md`.

**Landed** (2026-10-17, at close)
- **Plan:** ADR-001's close: review the work, then close and tag it.
- **Happened:** Four reviews ran from 2026-10-03 to 2026-10-17: the contract, `answer.py`, `dossier.py` and the parcel port. They settled decisions D1 to D35 and added the 30 Follow-up boxes above, all now ticked. The suite went from 214 tests to 496. The port's file became `parcels/port.py` (D33), following the kit's port vocabulary. The last box, `rejects_at`, landed at close and caught four planted defects the whole suite had missed. The clean clone was checked on 2026-10-17 with `scripts/clean-clone.sh`.
- **Lesson:** A test can exist and still pass on another rule's error. The done-when item asking for a rejecting test per rule was ticked at handoff, and the `answer.py`, dossier and port reviews each found planted defects that no test caught. Before ticking a done-when item about tests, plant a defect for each rule and watch its test fail.

## leg b — APN identity and owner-name normalization (feature) --- planned

**Done when**
- [ ] APN normalization turns `503-85-011` into `50385011` and `101-09-018a` into `10109018A`, per Parcel identity.
- [ ] `normalize_owner()` implements `owner-norm@1` step by step, with at least one test per step and per row of the step 4 table, and returns `None` for a blank name.
- [ ] `DOUGLAS RANCH LAND COMPANY LLC` normalizes to `DOUGLAS RANCH LAND CO LLC`, and `SMITH JOHN TR` and `SMITH JOHN` stay different.
- [ ] The match key strips exactly `TR`, `TRS`, `TRUSTEE`, `TRUSTEES`, `ETAL`, `ETUX` and `EST`, as whole tokens.
- [ ] `owner-norm@1` lives in one exported constant, for adapters to copy into `owner_norm_version`.

**Commits**
| # | | |
|---|---|---|
| 0 | ground truth | the spec's examples plus one case per step, written as the test table before any code |
| 1 | APN | APN normalization |
| 2 | owner-norm@1 | `normalize_owner()` and its version constant |
| 3 | match key | role-token removal |

**Watch**
- Step 6 strips the token `THE`, not the letters: `THEODORE SMITH` stays whole.
- Step 4 matches whole-token sequences after steps 2 and 3 have run, so `L.L.C.` arrives as `L L C`, and `COMPANYWIDE` stays as it is.
- Hyphens and apostrophes inside a name survive. Step 5 strips only the ends.
- Any change in output is a new version, `owner-norm@2`, because every Parcel records the version that produced it.

## leg c — measurement geometry and the ε band (feature) --- planned

**Done when**
- [ ] Transforms run CRS84 ↔ a region's measurement CRS with `always_xy=True`, and areas come out in international acres: a 1,000 m square in EPSG:26949 measures 247.1 acres.
- [ ] The spec's flood example reproduces. A 40-acre square parcel and a constraint covering a 12.1 m band along one edge, with errors of 5 m and 30 m, give ε 30.4 m, overlap fractions of 0.030 as mapped, 0.000 shrunk and 0.106 grown, and 1.2 overlapping acres.
- [ ] Distance bounds follow the spec's step 3 with ε 13.2 m, from errors of 5 m and 12.2 m. A line 100 m out gives 100.0, 86.8 and 113.2. A line 5 m out gives 5.0, 0.0 and 18.2. A line crossing deep through the parcel gives 0 for all three. A line that clips the parcel only within ε of its edge gives 0.0, 0.0 and 13.2.
- [ ] An overlap under 1 m² counts as 0.
- [ ] The geometry hash follows the spec's recipe. It is 16 lowercase hex characters, unchanged by a different starting vertex, ring orientation, a Z coordinate, or jitter below 1e-7°.
- [ ] The CRS84 envelope of a geometry grown by N metres, built with `transform_bounds`, contains the grown geometry.

**Commits**
| # | | |
|---|---|---|
| 0 | ground truth | the flood example and the four distance cases worked by hand, before any code |
| 1 | transforms | CRS84 ↔ measurement CRS, GeoJSON ↔ shapely, acres |
| 2 | geometry hash | the spec's recipe |
| 3 | overlap bounds | as mapped, shrunk and grown by ε; the 1 m² floor |
| 4 | distance bounds | the distance and its two bounds |
| 5 | query envelopes | the CRS84 envelope of a geometry grown by N metres |

**Watch**
- Overlap buffers the constraint. Only the distance upper bound buffers the parcel, and only inward. Buffering the parcel for overlap answers a different question.
- Buffer settings change answers. Use one setting everywhere, since changing it would change every overlap and proximity layer's `version`.
- A negative buffer of a thin feature returns an empty geometry. That is a lower bound of 0, not an error.
- Never measure in CRS84 or EPSG:3857. design.md's 928-acre section is what that produces.
- pyproj's wheel ships its own PROJ database. Set no PROJ environment variables (ADR-003).
- The overlap function snaps a ratio within 1e-9 of [0, 1] onto the range and raises beyond that. A ratio of 1.45 is a CRS bug, not noise. (D14)

## leg d — config files and their loaders (feature) --- planned

**Done when**
- [ ] `config/app.yaml` holds the spec's App config format with `contact: ${OBM_CONTACT}`, `snapshots.transmission.path: data/snapshots/hifld-transmission-lines.gpkg` and `sha256: 14a36263ef75317d0878f3d7bcc84029231104f2752cd424c9e3b9faf30e7681`.
      (Pulled from Housekeeping, 2026-10-01.)
- [ ] Loading `app.yaml` with `OBM_CONTACT` unset or empty fails with a message naming `OBM_CONTACT`. With it set, `contact` equals its value. No email address is committed anywhere.
- [ ] The snapshot check passes on the real snapshot where it exists, and fails on a missing file and on a copy with one byte changed. Tests use small temporary files, never the snapshot.
- [ ] `config/regions/maricopa-az.yaml`, `config/thresholds/solar-utility-scale.yaml` and `config/projections/land-screening-v1.yaml` hold the spec's examples, and the region carries `bbox: [-113.34, 32.69, -111.08, 34.05]`.
- [ ] Each loader enforces, with a test apiece, the rules in its spec section that need no registry:
  - missing and unknown keys
  - `confidence` values, and `sourced` needing `citation`
  - no two region files naming the same county
  - `bbox` in order
  - `apn_pattern` accepting `50385011` and `10109018A`
  - `contact: true` on owner and mailing paths
  - `parcel.*` paths checked against the Parcel model
- [ ] Threshold and region digests are the first 12 hex characters of SHA-256 over the file's bytes, and a whitespace-only edit changes them.

**Commits**
| # | | |
|---|---|---|
| 0 | ground truth | `shasum -a 256` of the snapshot matches the record in `data/snapshots/README.md` |
| 1 | app config | model, `${NAME}` for `contact`, the snapshot check, `config/app.yaml` |
| 2 | region | model and checks, `config/regions/maricopa-az.yaml` |
| 3 | thresholds | model, checks and digest, `config/thresholds/solar-utility-scale.yaml` |
| 4 | projection | model, contact marking, `parcel.*` path checks, `config/projections/land-screening-v1.yaml` |

**Watch**
- Only `contact` takes `${NAME}`. Nothing else expands environment variables.
- PyYAML reads an unquoted `04013` as the octal integer 2059, and `version: 1.0` as a float. Quote FIPS codes and versions, and reject non-strings.
- Digests cover the file's bytes. Hash the bytes read from disk, not the parsed YAML.
- `bbox` is stored unpadded. Padding needs the largest `search_radius_m`, which exists only once layers are registered, so startup wiring in [s-2dd81c] pads it.
- Three cross-checks need registries that don't exist yet: region ↔ adapter coverage in [s-8df673], and distance thresholds ↔ `search_radius_m` and layer paths ↔ `documented_keys` in [s-2dd81c].
- README's tree has no home for the app, region and projection loaders. Put them where the code wants them, and update the tree at handoff.
- A region is one county: `county_fips: "04013"`, a single quoted string, not a `counties` list (D2).
- `min_voltage_kv` is an integer. The threshold loader rejects anything else (D8).
- Check each threshold file's `name` and `version` against the spec's `name@version` grammar when it loads, so a bad name stops startup instead of failing mid-dossier when the first answer is built (D10). Region ids and projection names use the grammar's name half, `NAME_PATTERN` in `onebigmap.contract`, so check them at load too.
- The contract's `ContractModel` is strict, and `yaml.safe_load` output validates in Python mode: a list doesn't become a `tuple` (the region `bbox`), and a string doesn't become a `StrEnum` member. If the config models inherit `ContractModel`, type those fields `list[...]` or `Literal[...]`, or load through a JSON round trip; if they don't, say why in leg d's decisions.
      (Pulled from Housekeeping, 2026-10-03.)
- The projection file carries `County FIPS` after `APN` (D2). Excel shows `04013` as `4013`. That's display only; the file holds `04013`.
- The projection loader reads the unit of each exported `parcel.*` float path from the field's metadata (`Parcel.model_fields[name].metadata`), and stops startup on a float path with no unit. Integer paths need no unit (D3). The nullable `assessor_acres` is `Annotated[float | None, Field(gt=0), Unit.ACRES]`, with the unit outside the union. A loader that unwraps `float | None` itself finds no metadata there, so read `FieldInfo.metadata`, not the inner type. The projection loader gets units from `contract.unit_of()`, never by metadata position: a field's metadata also holds constraints such as `Gt(gt=0)`, in whatever order they were declared.

## leg e — layer protocol, ε verdicts, rule text and the two stubs (feature) --- planned

**Done when**
- [ ] `Layer`, `ProximityLayer` and `LayerContext` import from `onebigmap.layers.base` with the attributes the spec's Layer protocol lists, `documented_keys` and `search_radius_m` included.
- [ ] The registry holds layers by `key` and rejects a duplicate.
- [ ] The rule-text renderer reproduces the spec's three examples exactly: `mean_slope_pct 2.3 <= pass_max_pct 5.0`, `sfha_fraction 0.000 == 0`, and `sfha_fraction [0.000, 0.106] at ε 30.4 m spans 0, flag_max_fraction 0.020`.
- [ ] The ε-band verdict runs a layer's verdict rule at both bounds, per step 4 of Positional uncertainty. When the two differ, as with `pass` at one bound and `fail` at the other, the verdict is `flag`, `boundary_uncertain` is true, and `caveats` gains `<layer>: verdict changes within ε = <ε> m`. The overlap and proximity kinds both use it.
- [ ] `species` and `permits` answer through one stub implementation. Each answer validates as a `LayerAnswer` matching the spec: `not_evaluated`, `value` and `statistic` null, `source` `none`, `method` `not evaluated in this build`, `threshold_set` null, and `fetched_at` equal to `ctx.now`.
- [ ] `species` carries the spec's `planned_source` text verbatim. `permits` names the jurisdiction in its caveat (`Permitting authority: BUCKEYE.`), says `unknown` when the Parcel has none, and carries `jurisdiction` and a null `planned_source`.
- [ ] The cleanup marker for this leg, above `worst_of` and `count_verdicts` in `contract/dossier.py`, is gone. Either this leg calls the two helpers and the comment there says so, or the comment names who will and the marker moves to that leg. `git grep --untracked -n 'CLEANUP' -- ':/src'` finds no marker naming this leg.
      (From the dossier.py review, 2026-10-08. The helpers are public for this leg and the aggregate, per leg a's Decisions.)

**Commits**
| # | | |
|---|---|---|
| 0 | ground truth | the spec's rule examples, its ε flip example and the stubs' exact strings, copied into the tests before any code |
| 1 | rule text | the renderer, on leg a's number formats |
| 2 | ε verdict | the rule at both bounds, and a flip becoming `flag` |
| 3 | protocol | `Layer`, `ProximityLayer`, `LayerContext` |
| 4 | registry | layers by key |
| 5 | stub kind | one implementation, with `species` and `permits` as parameter modules |

**Watch**
- A stub's `fetched_at` is when the dossier was assembled. Take it from `ctx.now`, never the clock, or no test can pin it.
- In rule text a constant renders bare (`== 0`), while a keyed threshold takes its unit's format (`0.020`).
- `answer()` stays async even for the stubs, because the assembler awaits every layer the same way.
- Rule text widens on a false tie (D1): when a value would print equal to a threshold it doesn't equal, counting unprinted thresholds such as a constant `0`, every value and threshold in the string gains decimals together until none does. ε and constants keep their formats. Test these:
  | Input | Renders |
  | --- | --- |
  | slope 5.04 against 5 | `mean_slope_pct 5.04 > pass_max_pct 5.00` |
  | flood 0.0004 against constant 0 | `sfha_fraction 0.0004 > 0` |
  | hydrology 0.04 m against constant 0 | `flagged_flowline_distance_m 0.04 > 0` |
  | flood 0.0196 against 0.02 | `sfha_fraction 0.0196 <= flag_max_fraction 0.0200` |
  | flood exactly 0.02 against 0.02 | `sfha_fraction 0.020 <= flag_max_fraction 0.020` (no change) |
  | interval [0.0004, 0.106] | `sfha_fraction [0.0004, 0.1060] at ε 30.4 m spans flag_max_fraction 0.0200` |
  | the spec's three examples | unchanged |
- `Layer` declares `statistic` and `units`, and the kinds fill each answer from them. One parametrized test checks every layer's declared pair against the spec's Layer registry table (D4).
- Build `LayerContext.now` with `onebigmap.contract.utc_now()`. Datetimes in the contract truncate to whole seconds, so a `ctx.now` taken from the clock carries microseconds, and a stub's `fetched_at == ctx.now` fails for a reason nobody will guess.
      (Pulled from Housekeeping, 2026-10-03.)
- Documented-key types carry a unit on every float key, as `Annotated[float, Unit.…]`, so the projection loader can resolve it (D3). A nullable key such as `distance_m` ("float or null") is `Annotated[float | None, Unit.METERS]`. Written `Annotated[float, Unit.METERS] | None`, the unit sits inside the union, Pydantic's field metadata comes back empty, and the loader can't find it. Leg a's `test_every_float_field_declares_a_unit` shows the check.
- Every answer carries `layer_version`, and the kinds fill it from `Layer.version` the way they fill `statistic` and `units` (D15). `Layer.version` follows the grammar's version half, `VERSION_PATTERN` in `onebigmap.contract`. Check it when a layer registers, so a bad version stops startup instead of failing when the first answer is built.
- The record ties `rule` to `verdict` (D12): `pass`, `flag` and `fail` need one, and `info`, `unavailable`, `not_evaluated` and `not_applicable` can't have one. A stub's `rule` is null.
- The renderer has a fourth shape, for a proximity layer that finds nothing within `search_radius_m` (D12). Copy the spec's two examples into the tests beside the other three: `qualifying_line_distance_m > search_radius_m 25000.0 >= flag_max_m 8000.0` and `flagged_flowline_distance_m > search_radius_m 1000.0 >= 0`.

## Out of Scope
- The ArcGIS REST client, and the region ↔ adapter coverage check → [s-8df673]
- The 640.48-acre check on the demo parcel, which needs its recorded geometry → [s-8df673]
- Levenshtein distance for owner candidates → [s-973fce]
- Startup wiring: padding `bbox`, the search-radius and layer-path checks, the snapshot check at startup → [s-2dd81c]
- Computing N>1 aggregates. The model exists, and Phase 0 returns `null` → Option B
- Install and run instructions in the README → [s-8fc4a3]
