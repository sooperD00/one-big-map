# r-faab97-a-foundation-layer-answer.md

Review of `src/onebigmap/contract/answer.py` and `tests/contract/test_answer.py`, leg a
of [s-faab97], on 2026-10-06. The repo was at `beb8cbd`. The last commit to touch
either file was `2334a66`.

- Evidence for every item is in `e-faab97-a-foundation-layer-answer.md`, beside this
  file. E, N and M numbers below point into it.
- "Tested" means run that day on Python 3.14.4 and Pydantic 2.13.5.
- IDs continue this leg's series. D1–D11, C1–C8 and F1–F10 belong to the 2026-10-03
  contract review, and the sprint file cites them.
- This file holds two things: the decisions, and the coding agent's checklist. The
  hands-on exercises X1–X3 that the `e-` file cites are in the maintainer's teaching
  notes, not here.

## Decide

None of these blocks the demo, and none blocks leg a's handoff. Each says which leg
it should be settled before. A yes to any of D12–D15 is a spec edit first, then code.

All of them were decided on 2026-10-06, D15a included. Nothing here is still open.

This section is the record of what was chosen and why. The Agent Checklist carries
every decision in full, as text to paste and fixes to make, so the coding agent
works from the checklist and reads this section for the reasons. Under each decision,
"Docs first" names the TURN 1 edits that must land before its code.

- [x] **D12.** Decide: does the record tie `rule` to `verdict`? My recommendation:
      yes, `pass`, `flag` and `fail` carry a `rule` and `info` has none, because the
      spec already implies both and a `pass` with `rule: null` validates today.
  - Status: check before leg e, which renders rule text and builds the first answers.
  - Evidence: N1. `rule` is "the comparison that decided the verdict" (LayerAnswer
    table). The metric table under Threshold file format says "none (`info`)" for
    `ownership` and `comps`.
  - Leave `unknown` free. Flood's `unknown` carries a rule on
    `undetermined_fraction`; slope's has nothing to compare.
  - Inside this one: must `unavailable`, `not_evaluated` and `not_applicable` have a
    null `rule`? The spec is silent. I'd say yes, since no comparison ran.
  - Knock-on: N7. The spec doesn't say what `rule` reads when a proximity layer finds
    nothing. That needs an answer before [s-4b092b] leg a, whichever way this goes.
  - Decision:
    - Spec, LayerAnswer rule row: "Present when verdict is pass, flag or fail. Null for info, unavailable, not_evaluated and not_applicable. Either for unknown: present when a comparison decided it (flood's undetermined_fraction), null when none ran."
    - Spec, rule text (N7): "When a proximity layer finds nothing within search_radius_m, the rule states the bound: <metric> > search_radius_m <radius> >= <key> <threshold>. For example, qualifying_line_distance_m > search_radius_m 25000.0 >= flag_max_m 8000.0, or flagged_flowline_distance_m > search_radius_m 1000.0 >= 0."
    - Use >= between the radius and the threshold. The threshold loader allows a threshold equal to the radius, and > would then print a false line.
  - Docs first: P1 (the `rule` row), P4 (the bound form), P6 (why `>=`), P3 (leg e
    Watch), P7 ([s-4b092b] Watch). Code: TURN 4.
  - Review note: the reason for `>=` is a because-sentence, and the spec's own header
    sends those to design.md. P6 carries it.
  - Tested: enforced on today's code, the rule breaks one existing test,
    `test_info_may_carry_a_value` (`test_answer.py:84`), which keeps the fixture's
    rule under `info`.


- [x] **D13.** Decide: does the record reject an `unavailable` answer with
      `from_cache: true`? My recommendation: yes, because the spec says "Stub answers
      and `unavailable` answers are never cached" and it is one line beside the
      `stale` rule.
  - Status: check before [s-2dd81c] leg b.
  - Evidence: N2. It validates today, and with `stale: true` as well (tested).
  - The stub half can't be checked here. The record holds no layer kind, and
    `not_evaluated` also covers a region with no source wired. Leave that half to the
    never-cache rules [s-2dd81c] leg b already lists.
  - Decision:
    - Spec, LayerAnswer from_cache row: "Never true on an unavailable answer." Add a model check beside the stale rule. The stub half stays with [s-2dd81c] leg b, as the review proposes.
  - Docs first: P1 (the `from_cache` row), P7 ([s-2dd81c] Watch). Code: TURN 6.
  - Tested: enforced on today's code, no existing test breaks.

- [x] **D14.** Decide: does the record bound its numbers? My recommendation: yes to
      both parts, because zero and negative figures validate today, the leg already
      set the precedent with both acreages (`f80de8f`), and Conventions says an
      absent value is null, never `0`.
  - Status: check before leg c.
  - (a) `resolution_m` and `positional_error_m` are greater than 0. Today `0`, `-10`
    and `-5` validate (N3, E6).
  - (b) `value` is bounded by its unit: a `fraction` from 0 to 1, the other four
    units not negative. Today `1.5` and `-0.2` validate as `fraction`, and `-40` as
    `acres` (N3). This is the check that catches a share reported as a percent, the
    mix-up the spec's Units table warns about.
  - Cost of (b): float arithmetic can put an area ratio a hair above 1, so leg c's
    overlap function must clamp, or a correct answer fails to build.
  - Decisions:
    - (a) resolution_m and positional_error_m are greater than 0 when present.
    - (b) Spec, Units table: add a Range column. fraction runs from 0 to 1. percent, m, acres and usd_per_acre are not negative. (Slope percent has no upper bound: a 45° slope is 100%.)
    - Leg c Watch: "The overlap function snaps a ratio within 1e-9 of [0, 1] onto the range and raises beyond that. A ratio of 1.45 is a CRS bug, not noise."
  - Docs first: P1 (two rows and one bullet), P2 (the Range column), P3 (leg c
    Watch). Code: TURN 5.
  - Review note: the record can check `value` only. `detail` stays free-form (D6,
    D11), so a documented key such as `overlap_fraction_max` is bounded by the kind
    that fills it, not here.
  - Tested: enforced on today's code, no existing test breaks. `-0.0` passes as a
    `value`, since it is zero, and fails as `resolution_m`, since it is not greater
    than 0.

- [x] **D15.** Decide: should a saved answer say which layer version produced it? My
      recommendation: add `layer_version` to the record before leg e, or write one
      line in design.md saying an export can't be reproduced on its own, because
      design.md says "A verdict is reproducible or it is not evidence" and
      `Layer.version` lives only in the cache key.
  - Status: check before leg e.
  - Evidence: E5. A dossier saved as JSON or CSV can't show that a layer's logic
    changed between two runs.
  - Now is the cheap moment. No layer builds an answer yet and no cache row exists.
    A field added later turns every stored row into a miss ([s-2dd81c] leg b Watch).
  - The same question one level up: `threshold_digest` and `region_digest` are in the
    cache key and not in the Dossier. `threshold_set` shows name and version, but an
    edit without a version bump changes only the digest.
  - Decision:
    - LayerAnswer: add `layer_version` (string). It is the producing layer's
      `Layer.version` and follows the version half of the `name@version` grammar.
    - Dossier: add `threshold_digest` and `region_digest`, the same values as in the
      cache key. The assembler fills them in [s-2dd81c].
    - Spec examples: update both the LayerAnswer example and the Dossier example, so
      the round-trip test covers the new fields.
    - design.md, beside "A verdict is reproducible or it is not evidence", gains this
      paragraph. Its last two sentences are D15a's wording:
      "Each answer names the layer version that produced it, and each dossier names
      its threshold and region files by digest, so two saved dossiers can be compared
      without the cache. A CSV export is a view. It carries only the columns its
      projection names, so the JSON dossier is the record two runs are compared by."
  - Docs first: P1 (the `layer_version` row and the example), P5 (the Dossier rows
    and example), P6 (the design.md paragraph), P3 (leg e Watch), P7 ([s-2dd81c]
    Watch). Code: TURN 3.
  - Tested: the spec edits alone turn four tests in `test_spec_tables.py` red until
    TURN 3 lands the fields. That is the spec-table check doing its job.
  - Review note: one `region_digest` per dossier is well defined. A dossier is one
    county (`GET /dossier`: "all in `county`"), and a region is one county.

- [x] **D15a.** Decide: reword or drop the sentence that first closed D15's design.md
      paragraph, "A CSV export carries only threshold_set"? My recommendation: reword
      it, because the spec's sample projection has no `threshold_set` column, and
      after D15 `<layer>.layer_version` is a valid column too.
  - Status: tick a follow-up.
  - Evidence: spec, Column projection format. "`<layer>.*` reads that layer's
    LayerAnswer", the 25 sample columns name neither field, and the only reserved
    paths are `_.caveats` and `_.flags`.
  - Decision:
    - The sentence becomes: "A CSV export is a view. It carries only the columns its
      projection names, so the JSON dossier is the record two runs are compared by."
      D15's paragraph above already holds it.
    - No spec edit. `<layer>.threshold_set` and `<layer>.layer_version` are valid
      columns as the spec stands, because `<layer>.*` reads any LayerAnswer field.
      The digests have no path on purpose.
    - Deferred: add a path for the digests, such as a reserved `_.threshold_digest`,
      only when someone asks for provenance in the spreadsheet.
  - Docs first: P6 (the paragraph, with this sentence in it) and P10 (the deferral,
    filed as tech debt). Code: none.

- [x] **D16.** Decide: is `is_numeric` private, or the one shared bool guard? My
      recommendation: shared. Move it to `fields.py`, use it at `formats.py:28`, and
      test it directly, because the leg's Watch asks for one rule wherever a bool
      meets a number, there are two copies today, and no test pins this one.
  - Status: tick a follow-up.
  - Evidence: N5, M1. Dropping its bool check leaves all 368 tests green. Inside
    `_rules` the check can't fire: strict types reject a bool before the validator
    runs.
  - The other honest answer: rename it `_is_numeric`, since nothing outside
    `answer.py` imports it, and still test it directly.
  - Decision:
    - Move it to fields.py and use it at formats.py:28. Test it directly:
      - True and False → no
      - 1 and 1.0 → yes
      - np.float64 → yes (a float subclass)
      - np.float32 → no
      That direct test is what stops someone from dropping the bool check while all 368 tests stay green.
  - Docs first: none. Code: TURN 6.
  - Tested: today's `is_numeric` gives exactly those four answers. Three more worth
    a row: `np.int64(1)` → no, `np.bool_(True)` → no, `float("nan")` → yes, because
    it answers for the type, not for finiteness.

## Agent Checklist

Compiled 2026-10-06 from D12–D16, D15a included, and the `e-` file's findings. Every
"expect" below was measured that day by applying the whole change set to a scratch
copy, turn by turn. None of it is in the repo.

Rules for the agent:

1. Work the turns in order. Stop after each one and report what changed, the last
   line of `uv run pytest -q`, and any item whose "expect" didn't hold.
2. TURN 1 is docs only. No source or test file changes before it is done.
3. If an "expect" doesn't hold, stop and say so. Don't bend code or a test to fit it.
4. Item letters: **P** is text to paste into a doc, **C** is a check that changes
   nothing, **F** is a fix to source or tests.
5. Searches run from any folder in the repo. This Mac's `git grep -E` has no `\b`.
6. `housekeeping.md` and `techdebt.md` may hold uncommitted edits. Append to them.
   Don't reorder or reformat what is there.
7. Every decision is closed. If an item reads as a choice, stop and ask. Don't
   choose.
8. Line numbers are as the files stood on 2026-10-06, before any edit here. They
   drift as you go, so find the place by the name or text beside the number.
9. "Rejected at" a field means every error raised has that field first in its `loc`.
   F12 adds the helper that checks it, `rejects_at`, and later items use it.

Nothing here blocks the demo. Each status says what the item must land before.

| Turn | Holds | Suite at the end |
|---|---|---|
| 1 | docs | 4 failed, 364 passed. The four are in `test_spec_tables.py` |
| 2 | test gaps | the same 4 failed, and more passed |
| 3 | D15: `layer_version`, two digests | all green |
| 4 | D12: `rule` tied to `verdict` | all green |
| 5 | D14: bounds | all green |
| 6 | D13, D16 and three small fixes | all green |
| 7 | closing checks, ticks | all green |

### TURN 1: docs

- [x] **P1.** (check before leg c) Edit the LayerAnswer section of
      `docs/interface-spec.md`: one new row, four replaced rows, one new bullet, one
      new line in the example. The text is in the two P1 blocks below.
  - New row: put the `layer_version` row straight after the `layer` row.
  - Replaced rows: `rule`, `from_cache`, `resolution_m` and `positional_error_m`.
    Each row in the block replaces the table's row for the same field.
  - New bullet: put it after the bullet that starts "A non-null `value` carries its
    layer's `statistic` and `units`."
  - Example: add `  "layer_version": "1",` straight after `  "layer": "slope",`.
  - expect: the table has 21 rows, and the example has 21 keys.

- [x] **P2.** (check before leg c) In the same file, under `### Units`, replace the
      table with the P2 block below. It adds a Range column.
  - expect: no test reads this table, so nothing changes in the suite.

- [x] **P3.** (check before leg c) Edit `docs/sprints/remaining/sprint-faab97-foundation.md`
      in three places, from the P3 blocks below.
  - Leg a: paste the Follow-up block after the 2026-10-03 Follow-up list (`:70-79`).
  - Leg c: add the bullet to the end of its Watch list (`:124-129`).
  - Leg e: add the three bullets to the end of its Watch list (`:193-210`).

- [x] **P4.** (check before leg e) In `docs/interface-spec.md`, in the paragraph that
      starts "**`rule` text.**", paste the P4 sentences before "Numbers follow
      [Number formats](#number-formats)."
  - expect: the paragraph now shows five example strings.

- [x] **P5.** (check before leg e) Edit the Dossier section of
      `docs/interface-spec.md`, from the two P5 blocks below.
  - Table: put the two new rows straight after the `threshold_set` row.
  - Example: put the two new lines straight after the `"threshold_set"` line.
  - expect: the table has 9 rows, and the example has 9 keys.

- [x] **P6.** (check before leg e) Edit `docs/design.md` in two places, from the two
      P6 blocks below. Each block is one new paragraph.
  - Under "### 3. Judgment lives in config, not code", add the first block as its own
    paragraph, after the paragraph that ends "A verdict is reproducible or it is not
    evidence." (D15, D15a)
  - Under "## Why `rule` is a string", add the second block as the section's last
    paragraph. (D12)
  - No spec edit goes with the CSV sentence. A projection can already name
    `<layer>.threshold_set` or `<layer>.layer_version`.

- [x] **P7.** (carry forward to [s-2dd81c] and [s-4b092b]) Add the P7 bullets to the
      end of each sprint's Watch list:
      `docs/sprints/remaining/sprint-2dd81c-dossier-cache.md` (three bullets) and
      `docs/sprints/remaining/sprint-4b092b-proximity-raster-layers.md` (one).

- [x] **C9.** (tick a follow-up) Confirm the 2026-10-03 follow-ups landed, then tick
      D5 (both lines), D8, D10, D11, D4 and D1 at
      `docs/sprints/remaining/sprint-faab97-foundation.md:71-79`.
  - run: `git grep --untracked -nE '(MAX|COUNT|BOOLEAN|USD) =' -- ':/src/onebigmap/contract/enums.py'`
    - expect: no hits. The pattern is sound: `(MEAN|MEDIAN) =` finds two lines in
      that file.
  - run: `git grep --untracked -n -e 'KV' -e 'kV' -- ':/src' ':/tests'`
    - expect: three hits, all in tests that reject it: `test_answer.py:145`,
      `test_formats.py:49` and `test_formats.py:131`.
  - look: `src/onebigmap/contract/answer.py:45` → expect
    `value: int | float | NonEmptyStr | None` (D5)
  - look: `src/onebigmap/contract/answer.py:86-100` → expect the three-way rule on
    number, string and null (D4)
  - look: `tests/contract/test_answer.py:286-306` → expect the `date`, NaN and NumPy
    cases (D11)
  - look: `tests/contract/test_fields.py:82-140` → expect the grammar held to the
    spec's, accept and reject lists, and a `fullmatch` test (D10)
  - look: `tests/contract/test_formats.py:102-134` → expect five `decimals` tests (D1)

- [x] **P8.** (tick a follow-up) In `docs/interface-spec.md`, under `## Verdicts`,
      add this sentence to the end of the bullet that starts "A layer never raises on
      upstream failure": `` `<error class>` is the exception's class name alone, such
      as `ReadTimeout`: no module path and no message. ``
  - For the maintainer, before handing this file over: P8 is the reviewer's reading
    of `<error class>`, not one of the decisions above. Strike P8 and the pattern
    change in F26 together if a dotted name such as `httpx.ReadTimeout` should pass.
  - For the agent: if P8 is still here, it stands. Do it.

- [x] **P9.** (tick a follow-up) Append the four P9 items to
      `docs/sprints/housekeeping.md`: three `stack:` notes and one `kit:` item.
  - run first, for each ID: `git grep --untracked b5016f` (then `62d0cb`, `648b9a`,
    `26a1ca`)
    - expect: hits only in this review file. If an ID is in use elsewhere, make a
      new one with `openssl rand -hex 3`.

- [x] **P10.** (tech debt) Append the two P10 items to `docs/sprints/techdebt.md`.
      The first records that `frozen` is shallow. The second records D15a's deferral.
  - run first: `git grep --untracked 06dd86`, then `git grep --untracked 30b755`
    - expect: hits only in this review file. If an ID is in use elsewhere, make a
      new one with `openssl rand -hex 3`, and use it at F29 too.

- [x] End of TURN 1. Run `uv run pytest -q`.
  - expect: `4 failed, 364 passed`. The four are
    `test_field_names_match_the_spec` and `test_nullability_matches_the_spec`, each
    for LayerAnswer and for Dossier. They stay red until TURN 3. Any other failure
    means stop.

P1 block, the LayerAnswer table rows. The first is new, the other four replace rows:

```
| `layer_version` | string | The `version` of the layer that produced this answer. The version half of `name@version` |
| `rule` | string or null | The comparison that decided the verdict, rendered as text. Not executable. Present when `verdict` is `pass`, `flag` or `fail`. Null for `info`, `unavailable`, `not_evaluated` and `not_applicable`. Either for `unknown`: present when a comparison decided it (flood's `undetermined_fraction`), null when none ran. Format in [Threshold file format](#threshold-file-format) |
| `from_cache` | bool | True when the assembler served this answer from the cache. Never true on an `unavailable` answer |
| `resolution_m` | number or null | Raster cell size. Null for vector sources. Greater than 0 when present |
| `positional_error_m` | number or null | The constraint's horizontal error. ε is `detail.epsilon_m`. Null when the layer makes no geometric comparison. Greater than 0 when present |
```

P1 block, the new bullet under that table:

```
- A number `value` lies inside its unit's range. See [Units](#units).
```

P2 block, the Units table:

```
| Unit | Used for | Range |
| --- | --- | --- |
| `percent` | Slope gradient: rise ÷ run × 100. Never a share. Shares are `fraction` | Not negative. No upper bound: a 45° slope is 100% |
| `fraction` | Shares from 0 to 1 | 0 to 1 |
| `m` | Distance, length | Not negative |
| `acres` | Area | Not negative |
| `usd_per_acre` | Price per area | Not negative |
```

P3 block for leg a:

```
**Follow-up** (2026-10-06, from the answer.py review; D12 to D15 are in the spec)
- [c] D12: Tie `rule` to `verdict` in `LayerAnswer`: present for `pass`, `flag` and `fail`, null for `info`, `unavailable`, `not_evaluated` and `not_applicable`, either for `unknown`. Test each.
- [c] D13: Reject an `unavailable` answer with `from_cache: true`.
- [c] D14: Make `resolution_m` and `positional_error_m` greater than 0 when present, and hold a number `value` to its unit's range: `fraction` from 0 to 1, the other four units not negative. Test each unit.
- [c] D15: Add `layer_version` to `LayerAnswer`, and `threshold_digest` and `region_digest` to `Dossier`. Export the grammar's version half as `VERSION_PATTERN`. Update the spec's two examples and the fixtures, and test that the answer fixture equals the spec's example.
- [c] D16: Move `is_numeric` to `fields.py`, use it in `format_number`, and test it directly, NumPy scalars included.
- [c] Close the test gaps the review's mutation runs found: F11 to F18 in `docs/sprints/reviews/r-faab97-a-foundation-layer-answer.md`.
```

P3 block for leg c:

```
- The overlap function snaps a ratio within 1e-9 of [0, 1] onto the range and raises beyond that. A ratio of 1.45 is a CRS bug, not noise. (D14)
```

P3 block for leg e:

```
- Every answer carries `layer_version`, and the kinds fill it from `Layer.version` the way they fill `statistic` and `units` (D15). `Layer.version` follows the grammar's version half, `VERSION_PATTERN` in `onebigmap.contract.fields`. Check it when a layer registers, so a bad version stops startup instead of failing when the first answer is built.
- The record ties `rule` to `verdict` (D12): `pass`, `flag` and `fail` need one, and `info`, `unavailable`, `not_evaluated` and `not_applicable` can't have one. A stub's `rule` is null.
- The renderer has a fourth shape, for a proximity layer that finds nothing within `search_radius_m` (D12). Copy the spec's two examples into the tests beside the other three: `qualifying_line_distance_m > search_radius_m 25000.0 >= flag_max_m 8000.0` and `flagged_flowline_distance_m > search_radius_m 1000.0 >= 0`.
```

P4 block:

```
When a proximity layer finds nothing within `search_radius_m`, the rule states the bound: `<metric> > search_radius_m <radius> >= <key> <threshold>`. For example, `qualifying_line_distance_m > search_radius_m 25000.0 >= flag_max_m 8000.0`, or `flagged_flowline_distance_m > search_radius_m 1000.0 >= 0`.
```

P5 block, the two new Dossier table rows:

```
| `threshold_digest` | string | First 12 hex characters of SHA-256 over the threshold file's bytes. The same value as in the [Cache](#cache) key |
| `region_digest` | string | First 12 hex characters of SHA-256 over the region file's bytes. The same value as in the [Cache](#cache) key |
```

P5 block, the two new lines for the Dossier example:

```
  "threshold_digest": "3f9a1c0b72de",
  "region_digest": "a41be8807c15",
```

P6 block, the paragraph for "### 3. Judgment lives in config, not code":

```
Each answer names the layer version that produced it, and each dossier names its threshold and region files by digest, so two saved dossiers can be compared without the cache. A CSV export is a view. It carries only the columns its projection names, so the JSON dossier is the record two runs are compared by.
```

P6 block, the paragraph for "## Why `rule` is a string":

```
When a proximity layer finds nothing inside its search radius, the rule prints `>=` between the radius and the threshold. The threshold loader allows a threshold equal to the radius, and `>` would then print a false line.
```

P7 block for [s-2dd81c]:

```
- (leg a) The assembler fills the Dossier's `threshold_digest` and `region_digest` from the loaded files, the same two values the cache key uses (D15). An `unavailable` answer it builds for a layer that missed its timeout carries that layer's `version` in `layer_version`, and a null `rule` (D12).
- (leg b) Set `from_cache` and `stale` by building a new record: `LayerAnswer.model_validate({**answer.model_dump(), "from_cache": True, ...})`. Never `model_copy(update=...)`, which skips every validator: it returns `stale: true` beside `from_cache: false` with no error, and its `detail` and `caveats` are the cached original's own objects. `frozen` stops assignment only, so appending the stale caveat to `answer.caveats` in place edits the cached answer too. Build a new list.
- (leg b) The record rejects an `unavailable` answer with `from_cache: true` (D13), so a cache that stored one would fail when it read the row back. Stubs have no such guard, because the record holds no layer kind.
```

P7 block for [s-4b092b]:

```
- (legs a and b) When nothing qualifies within `search_radius_m`, `value`, `statistic` and `units` are null and the verdict is still `pass` or `fail`, so the record requires a `rule` (D12). Use the renderer's bound form: `flagged_flowline_distance_m > search_radius_m 1000.0 >= 0` for hydrology, `qualifying_line_distance_m > search_radius_m 25000.0 >= flag_max_m 8000.0` for transmission.
```

P9 block:

```
- [c] [h-b5016f] stack: pydantic — `model_copy(update=...)` skips validation, so no validator runs on the copy and a cross-field rule can be broken with no error. On a frozen model it is the obvious way to change one field, which makes it easy to reach for. Build the changed record with `Model.model_validate({**m.model_dump(), ...})` instead. The copy is also shallow: its lists and dicts are the original's own objects. Verified on Pydantic 2.13.5. The docs say "the data is not validated before creating the new model."
      (Found in the answer.py review, 2026-10-06.)
- [c] [h-62d0cb] stack: pydantic — a strict `float` field accepts anything with `__float__`, not only `float` and `int`. `Decimal("2.5")` and `Fraction(1, 4)` convert, `np.int64(640)` becomes `640.0` and `np.bool_(True)` becomes `1.0`, all without complaint, and in an `int | float` union a NumPy integer lands as a float. Only `bool` and `str` are refused. This extends the note "NumPy scalars slip into models". Verified on Pydantic 2.13.5 and NumPy 2.5.3. The docs' conversion table lists only `float` and `int`.
      (Found in the answer.py review, 2026-10-06.)
- [c] [h-648b9a] stack: pytest — `pytest.raises(ValidationError, match="value")` passes for every Pydantic error. `match` is `re.search` over the error's text, and that text always holds `input_value=` and a clipped repr of the input, so a short common word matches by accident. Assert on `exc.errors()[i]["loc"]` or `["type"]`, or match a phrase only your own message contains. Verified on pytest 9.1.1 and Pydantic 2.13.5.
      (Found in the answer.py review, 2026-10-06.)
- [c] [h-26a1ca] kit: seven fixes to the review prompt, found while running it on a two-file review.
      (Raised in the answer.py review, 2026-10-06.)
      - [c] The memory guards name tools one harness has and another doesn't (`memory_read`, `conversation_search`, `recent_chats`). Say what to do when they are absent, and name the project docs that carry intent, so the intent pass has something to read.
      - [c] [t-b6ac9f] says "record who found each finding" was added to the prompt. It isn't there. Add a Found by column to the COMPARE table: human, review agent, spec or tool.
      - [c] Say whether EXPECT is written before or after reading the file under review. Before is the blinder check.
      - [c] Replace step 2's open question with the table that was agreed: E#, Status, Evidence, Found by, Lands in.
      - [c] "One commit" doesn't fit a file with several commits behind it. Say: review the files as they stand, and list the commits.
      - [c] The template numbers nothing. Say that D, C and F numbers continue the leg's series, so a sprint file's "(D5)" stays unique, and name a letter for paste-ready doc edits.
      - [c] "Docs before code" and a test that reads the spec's tables make a red window between the docs turn and the code turn. Say it is expected, and have the checklist name the tests that go red and the turn that turns them green.
```

P10 block:

```
- [c] [t-06dd86] A frozen contract model still lets `detail` and `caveats` change in place. `frozen=True` stops assignment to a field, not edits inside a dict or list the field holds, so `answer.caveats.append(...)` succeeds and no validator runs. Nothing edits an answer in place today: a layer builds one and hands it on, and [s-2dd81c] carries a Watch to build a new record when it sets `from_cache` and `stale`. Worth doing if an in-place edit ever ships a record that breaks its own rules: type `caveats` as `tuple[NonEmptyStr, ...]` and hand out `detail` through a read-only mapping. Both change what every layer passes in, so they wait for a reason.
      (Found in the answer.py review, 2026-10-06.)
- [c] [t-30b755] A CSV export can't carry the dossier's `threshold_digest` or `region_digest`. No projection path reaches a field of the Dossier itself: `parcel.*` reads the Parcel, `<layer>.*` reads a LayerAnswer, and the reserved paths are `_.caveats` and `_.flags`. That is on purpose. The CSV is a view, and the JSON dossier is the record two runs are compared by (design.md, commitment 3). `<layer>.threshold_set` and `<layer>.layer_version` are valid columns already. Worth doing when someone asks for provenance in the spreadsheet: add reserved paths such as `_.threshold_digest` and `_.region_digest` to the spec's Column projection format, and have the projection loader accept them.
      (Decided in the answer.py review, D15a, 2026-10-06.)
```

### TURN 2: quick fixes, tests only

All in `tests/contract/test_answer.py`. No source file changes. Each test is green
when written, because the model already behaves this way. M numbers are the planted
defects in the `e-` file.

- [x] **F11.** (tick a follow-up) Beside `test_stale_from_cache_is_accepted` (`:196`),
      add a test that an ordinary cache hit loads: set `from_cache` true and leave
      `stale` false.
  - expect: it loads, with `from_cache` true and `stale` false. Catches M3.

- [x] **F12.** (tick a follow-up) Add a helper beside `rejects` (`:16`) that pins the
      field, and use it where a field's own type or pattern should reject.

  ```python
  def rejects_at(record: dict, field: str) -> None:
      with pytest.raises(ValidationError) as caught:
          load(record)
      assert {error["loc"][:1] for error in caught.value.errors()} == {(field,)}
  ```

  - Use it at `:62` in place of `match="value"`, at `:252` in place of
    `match="layer"`, and at the nine calls that pass no match: `:73`, `:148`, `:244`,
    `:264`, `:332`, `:342`, `:347`, `:352`, `:357`. At `:244` the field is `key`, and
    at `:264` it is `caveats`.
  - Add two rows that only the blank rule can reject: `value` of `""` and of `"   "`
    with `statistic="categorical"` and `units=None`, rejected at `value`.
  - `loc[:1]`, not `loc[0]`: a cross-field error has an empty `loc`, and `[0]` would
    raise `IndexError` in place of a clean failure.
  - expect: the 35 cases behind those eleven calls, and the two new rows, each fail
    at exactly the field named. Catches M2.

- [x] **F13.** (tick a follow-up) Test `source_date`, which no test sets today.
  - Accept `"2024-11-05"`: the field equals `date(2024, 11, 5)`, and
    `model_dump_json()` contains `"source_date":"2024-11-05"`.
  - Reject at `source_date`: `"2024-11-05T00:00:00Z"`, `"11/05/2024"`,
    `1730764800000`, `"2024-13-01"`.
  - expect: as listed. Catches M4.

- [x] **F14.** (tick a follow-up) Test the basis as a closed list. Parametrize
      `test_a_positional_error_with_its_basis_is_accepted` (`:183`) over `published`,
      `map_scale` and `assumed`, and add a rejection of `"surveyed"` at
      `positional_error_basis`.
  - expect: three accepted, one rejected. Catches M5.

- [x] **F15.** (tick a follow-up) Add one parametrized test that a record of each kind
      loads, then round-trips as JSON text and as Python objects. Kinds: categorical
      (`value="BLM"`, `statistic="categorical"`, `units=None`); a null value under
      `pass`; `unknown`, `not_evaluated` and `not_applicable` through `no_value()`;
      `unavailable` through `no_value()` with its method and a caveat.
  - For the null value under `pass`, null `value`, `units` and `statistic` by hand
    and keep the fixture's rule. `no_value()` nulls the rule too, and TURN 4 makes a
    `pass` without one invalid.
  - Assert `json.loads(answer.model_dump_json()) == record` and
    `LayerAnswer.model_validate(answer.model_dump()) == answer`.
  - expect: all six pass. Catches M7 inside this file, and covers E8 and E15.

- [x] **F16.** (tick a follow-up) `test_a_non_finite_number_is_rejected` (`:360`)
      feeds NaN in as a Python object only, under a comment that says JSON can't
      carry it. Correct the comment, and add the same check for JSON text.
      `json.dumps` writes `NaN`, and Pydantic's parser reads it.
  - Parametrize `NaN`, `Infinity`, `-Infinity` and `1e400` over `value`,
    `resolution_m` and `positional_error_m`. Splice each token into the JSON text
    the way `:316-318` does. For `positional_error_m`, set a basis too.
  - expect: all twelve rejected at the field named.

- [x] **F17.** (tick a follow-up) Beside `test_an_int_stays_an_int` (`:37`), test that
      `positional_error_m` of `30` with basis `assumed` stays an `int`, and that the
      JSON contains `"positional_error_m":30,`.
  - expect: passes. Catches M6.

- [x] **F18.** (tick a follow-up) Add `test_the_model_is_frozen` for LayerAnswer, as
      `tests/contract/test_parcel.py:347` does for Parcel: assigning `answer.stale`
      raises `ValidationError`.
  - expect: passes.

- [x] End of TURN 2. Run `uv run pytest -q`.
  - expect: the same four failures as TURN 1, and nothing else.

### TURN 3: D15, `layer_version` and the two digests

- [x] **F19.** (check before leg e) In `tests/contract/test_spec_tables.py`, add a
      test that the `answer_json` fixture equals the spec's example: parse the first
      `json` block under `## The LayerAnswer record` and compare it with the fixture.
  - expect: red at first. The spec's example has `layer_version` since P1, and the
    fixture doesn't. This is the test that makes "verbatim" in `conftest.py:52` true.

- [x] **F20.** (check before leg e) Add the three fields.
  - `src/onebigmap/contract/fields.py`, beside `NAME_PATTERN`: export
    `VERSION_PATTERN = rf"^{_VERSION}$"` with a docstring, a `Version` type on that
    pattern, and a `FileDigest` type on `^[0-9a-f]{12}$`.
  - `src/onebigmap/contract/answer.py`: `layer_version: Version`, straight under
    `layer`.
  - `src/onebigmap/contract/dossier.py`: `threshold_digest: FileDigest` and
    `region_digest: FileDigest`, straight under `threshold_set`.
  - `tests/contract/conftest.py`: `answer_json` gains `"layer_version": "1"` under
    `"layer"`.
  - `tests/contract/test_dossier.py`: `dossier_json` (`:45`) gains the two digests
    from the spec's example.
  - expect on the way: with the fixture changed and the model not, every test that
    loads `answer_json` fails on "Extra inputs" (84 of the 368 that exist today).
    With the models changed and `dossier_json` not, the dossier tests fail on a
    missing field (17 of today's). With all five files changed, no failures, and
    F19 is green.

- [x] **F21.** (check before leg e) Test the new fields.
  - `tests/contract/test_fields.py`, beside the name-half tests (`:134-140`):
    `re.fullmatch(VERSION_PATTERN, ...)` accepts `1`, `0.4.0`, `1+14a36263ef75` and
    `2026-10-01`, and rejects `""`, `1.`, `v 1`, `slope@1` and `"1\n"`.
  - `tests/contract/test_answer.py`: `layer_version` of `""`, `"slope@1"` and `"1."`
    rejected at `layer_version`.
  - `tests/contract/test_dossier.py`: each digest rejects `"0123456789AB"`,
    `"0123456789a"`, `"0123456789abc"` and `"g123456789ab"`.
  - expect: as listed.

- [x] End of TURN 3. Run `uv run pytest -q` → expect no failures.

### TURN 4: D12, `rule` tied to `verdict`

- [x] **F22.** (check before leg e) In `src/onebigmap/contract/answer.py`, add two
      sets beside `NO_VALUE_VERDICTS` and two checks in `_rules`, after the `stale`
      rule.
  - `RULE_VERDICTS`: `pass`, `flag`, `fail`. Their answer has a `rule`.
  - `NO_RULE_VERDICTS`: `info`, `unavailable`, `not_evaluated`, `not_applicable`.
    Their `rule` is null. `unknown` is in neither.
  - Write each message as a fixed sentence, such as "pass, flag and fail answers
    carry a rule". An f-string on the verdict prints "a info answer" and
    "a unavailable answer", as `answer.py:83` does today. Leave `:83` as it is.
  - `RULE_VERDICTS` is the same three as `RANKED_VERDICTS` in `dossier.py:19`.
    `dossier.py` imports `answer.py`, not the other way, so keep both and add one
    test in `tests/contract/test_dossier.py` that `set(RANKED_VERDICTS) == RULE_VERDICTS`.
  - expect: `uv run pytest -q` shows exactly one failure,
    `test_info_may_carry_a_value`, which keeps the fixture's rule under `info`.

- [x] **F23.** (check before leg e) Update and add tests in
      `tests/contract/test_answer.py`.
  - `test_info_may_carry_a_value` (`:84`): set `rule=None` with the verdict.
  - `test_value_is_null_for_the_no_value_verdicts` (`:76`): set `rule=None` too, so
    each record breaks one rule and the order of checks in `_rules` can't matter.
  - Reject, with a `match` on your message: `rule=None` under `pass`, `flag` and
    `fail`; a rule under `info`; a rule under `not_evaluated`, `not_applicable` and
    `unavailable`. Build those last three with the `no_value()` helper (`:21`), and
    give `unavailable` its method and a caveat, so the rule is the only thing wrong.
  - Accept: `unknown` with a rule and without one; `info` with a null rule; a null
    `value` under `pass` with the rule
    `flagged_flowline_distance_m > search_radius_m 1000.0 >= 0`.
  - expect: no failures.

### TURN 5: D14, bounds

- [x] **F24.** (check before leg c) Bound the two metadata figures.
  - `src/onebigmap/contract/fields.py`, beside `Number`:
    `PositiveNumber = Annotated[int, Field(gt=0)] | Annotated[float, Field(gt=0)]`.
  - `src/onebigmap/contract/answer.py`: `resolution_m: PositiveNumber | None` and
    `positional_error_m: PositiveNumber | None`.
  - Put the bound on each member, as written. `Annotated[int | float, Field(gt=0)]`
    validates the same, but its JSON Schema says `"gt": 0`, which JSON Schema doesn't
    know. The form above says `exclusiveMinimum: 0` for both members.
  - Tests: `resolution_m` rejects `0`, `-10` and `-0.0`, and accepts `0.5`.
    `positional_error_m` rejects `0` and `-5`, with a basis set. Use `rejects_at`.
  - expect: no existing test fails, and `test_an_int_stays_an_int` still passes.

- [x] **F25.** (check before leg c) Bound `value` by its unit, in the number branch
      of `_rules` (`answer.py:89-95`): not negative, and at most 1 when `units` is
      `fraction`.
  - Reject, one row per unit: `(-0.1, "mean", "percent")`,
    `(-0.1, "fraction", "fraction")`, `(-1, "min", "m")`, `(-40, "sum", "acres")`,
    `(-1, "median", "usd_per_acre")`, and `(1.5, "fraction", "fraction")`.
  - Accept the edges: `0`, `1` and `1.0` as `fraction`; `250.0` as `percent`, which
    is ground steeper than 45°; `-0.0` as `m`, which is zero.
  - Leave `detail` alone. It stays free-form.
  - expect: no existing test fails.

### TURN 6: D13, D16 and three small fixes

- [x] **F26.** (tick a follow-up) Needs P8. In `src/onebigmap/contract/answer.py:31`,
      rename `_UNAVAILABLE_METHOD` to `_REQUEST_FAILED`, add a comment saying it is
      the text of the `method` field on an `unavailable` answer, and tighten the
      pattern to `request failed: [A-Za-z_][A-Za-z0-9_]*`. Keep `fullmatch`.
  - Tests, in `test_unavailable_needs_the_method_format` (`:213`): add the rejected
    rows `request failed: ReadTimeout('')`, `request failed: 'features'`,
    `request failed: 503` and `request failed: httpx.ReadTimeout`. Add an accepted
    case for `SourceUnavailable` and `TimeoutError`.
  - expect: the five rows already there still fail. No existing test breaks.

- [x] **F27.** (check before [s-2dd81c] leg b) D13. In `_rules`, beside the `stale`
      rule, reject `unavailable` with `from_cache` true.
  - Tests: an otherwise valid `unavailable` record with `from_cache=True` is
    rejected, and so is the same record with `stale=True` added.
  - expect: no existing test fails.

- [x] **F28.** (tick a follow-up) D16. Move `is_numeric` from `answer.py:34` to
      `src/onebigmap/contract/fields.py`, import it in `answer.py`, and use it at
      `src/onebigmap/contract/formats.py:28`: `if not is_numeric(value):`.
  - Tests, in `tests/contract/test_fields.py`: `True` and `False` → no; `1` and
    `1.0` → yes; `np.float64(1.5)` → yes; `np.float32(1.5)` → no; `np.int64(1)` →
    no; `np.bool_(True)` → no; `"1"` and `None` → no; `float("nan")` → yes.
  - run: `git grep --untracked -n 'is_numeric' -- ':/src' ':/tests'`
    - expect: one definition in `fields.py`, an import and a use in `answer.py`, an
      import and a use in `formats.py`, and the new tests. Nothing else.

- [x] **F29.** (tech debt) Add one sentence to the `LayerAnswer` docstring
      (`answer.py:40`): frozen stops assignment, not edits inside `detail` or
      `caveats`, and a changed answer is a new record built with `model_validate`.
      Cite `[t-06dd86]`.
  - expect: the comment is true as written, and P10 is in `techdebt.md`.

- [x] **F30.** (tick a follow-up) In `tests/contract/test_answer.py`, make `match`
      required in `rejects` (`:16`): `def rejects(record: dict, match: str) -> None:`.
      Add a one-line comment above it: pass a phrase from the message you expect,
      never a bare field name.
  - Why: F12 left no caller without a match, so the default only lets the no-match
    form come back. The coding agent raised it after TURN 2, and it was added here
    on 2026-10-06.
  - Leave the `rejects` helpers in `tests/contract/test_parcel.py` (`:35`) and
    `tests/contract/test_dossier.py` (`:18`) alone. They still have 15 and 3 calls
    with no match, and leg a's 2026-10-06 Follow-up list now carries a line for them.
  - expect: no test changes result. A call with no match now fails with `TypeError`.

- [x] End of TURN 6. Run `uv run pytest -q` → expect no failures.

### TURN 7: closing checks

- [x] **C10.** (tick a follow-up) Plant each defect below, run `uv run pytest -q`, and
      put the line back. Finish with `git diff --stat`, which must show nothing you
      didn't mean to keep.
  - expect: every one fails at least one test.

  | Plant | Where | Fails |
  |---|---|---|
  | drop `and not isinstance(value, bool)` | `is_numeric` in `fields.py` | F28's test |
  | `NonEmptyStr` → `str` in `value` | `answer.py` | F12's rows |
  | `self.stale and not self.from_cache` → `self.stale != self.from_cache` | `answer.py` | F11 |
  | `source_date: date \| None` → `NonEmptyStr \| None` | `answer.py` | F13 |
  | `PositionalErrorBasis \| None` → `NonEmptyStr \| None` | `answer.py` | F14 |
  | `positional_error_m` → `Annotated[float, Field(gt=0)] \| None` | `answer.py` | F17 |
  | `is Verdict.UNAVAILABLE` → `in NO_VALUE_VERDICTS`, on the method rule | `answer.py` | F15, in `test_answer.py` itself |
  | delete the `raise` of each rule added in TURNs 4 to 6, one at a time | `answer.py` | that rule's reject test |

- [x] **C11.** (tick a follow-up) Run
      `uv run pytest tests/contract/test_answer.py --cov=onebigmap.contract.answer --cov-branch --cov-report=term-missing`.
  - expect: 100%, with nothing under Missing and 0 under BrPart.

- [x] **C12.** (tick a follow-up) Look for leftovers.
  - run: `git grep --untracked -n -e '_UNAVAILABLE_METHOD' -e 'match="value"' -e 'match="layer"' -- ':/src' ':/tests'`
    - expect: no hits. Positive control: the same command with `-e 'rejects_at'`
      finds the helper.
  - run: `git grep --untracked -n -e 'layer_version' -e 'threshold_digest' -- ':/src' ':/tests' ':/docs/interface-spec.md'`
    - expect: hits in the spec, `answer.py`, `dossier.py`, `conftest.py`,
      `test_answer.py` and `test_dossier.py`.
  - run: `git grep --untracked -nE 'rejects\([a-z_]+\)$' -- ':/tests/contract/test_answer.py'`
    - expect: no hits. Positive control: the same pattern on
      `':/tests/contract/test_parcel.py'` finds 15 calls.

- [x] **P11.** (tick a follow-up) Tick the 2026-10-06 Follow-up items in
      `docs/sprints/remaining/sprint-faab97-foundation.md`, and tick each item here.
  - Leave that list's last line unticked, the one about `test_parcel.py` and
    `test_dossier.py`. It isn't this checklist's work.

### Already tracked, and handled by design

- already tracked: [s-4b092b] leg c Watch. A layer hands the model Python numbers,
  not NumPy scalars (E3).
- already tracked: [h-2c3eb1]. Ruff will close up the three blank lines at
  `test_answer.py:127-129`.
- already tracked: [h-f7478e]. Pyright, for a NumPy scalar passed where a `float` is
  declared.
- already tracked: [s-faab97] leg a Done-when, first box. The clean clone.
- handled by design; verify: a stale answer needs no particular caveat (N11).
  - look: `docs/design.md` → Why two timestamps
  - expect: the fact lives in the `stale` field, so a caveat's wording isn't a
    contract.
- handled by design; verify: `pass` or `fail` with a null `value` (E1).
  - look: `docs/interface-spec.md` → Distance keys, last line
  - expect: "the verdict is evaluated as if the distance exceeded it".
- handled by design; verify: one cross-field error at a time (N9).
  - look: `src/onebigmap/contract/answer.py:80-114`
  - expect: each rule raises as soon as it fails. A caller that fixes one error may
    meet the next.
- not ordered: field-guide entries and their pointers in source. They wait for the
  maintainer's pick from the teaching file.

   <!-- When I'm satisfied I'll give this file to the coding agent -->

Sources:

- https://pydantic.dev/docs/validation/latest/api/pydantic/base_model/ — `model_copy`: the update data is not validated (N6, P7, P9)
- https://pydantic.dev/docs/validation/latest/concepts/models/ — frozen models are "faux" immutable: a dict inside can still change (E9)
- https://pydantic.dev/docs/validation/latest/concepts/validators/ — an `after` model validator runs once the whole model is valid, and returns the instance (N9)
- https://pydantic.dev/docs/validation/latest/concepts/conversion_table/ — a strict `float` accepts an `int`; the table doesn't list `__float__` objects, which the probe found (E3)
- https://pydantic.dev/docs/validation/latest/api/pydantic/config/ — `allow_inf_nan`, and `ser_json_inf_nan` writing NaN as `null` (E7)
- https://docs.pytest.org/en/stable/reference/reference.html#pytest.raises — `match` is `re.search` over the exception's text (E12, F12)
- https://coverage.readthedocs.io/en/latest/branch.html — what branch coverage measures (E11, C11)
- https://docs.python.org/3/library/stdtypes.html — `bool` is a subclass of `int` (D16)
- https://pydantic.dev/docs/validation/latest/concepts/strict_mode/ — strict mode still reads a date from its JSON string (F13)
- https://docs.python.org/3/library/re.html — `fullmatch`, and `$` matching before a final newline (F21, F26)
