# e-faab97-a-foundation-layer-answer.md

Blind buddy check for leg a of sprint faab97: what `answer.py` and its test file
should handle, written before looking at how they do it.

- Written: 2026-10-06. The repo was at `beb8cbd`. The last commit to touch either
  file was `2334a66`.
- Seen when these lines were written: the leg title, the five commit subjects that
  touch the two files, and the human's `g-` note.
- Not yet seen: the body of either file, the interface spec, the design doc, the
  repo tree, the stack notes.
- The E-lines below are frozen. The comparison goes in the table under them.

## Expect

### `src/onebigmap/contract/answer.py`

- **E1.** Value and verdict agree, in both directions: a no-value verdict never
  carries a value, and a value-bearing verdict never lacks one.
- **E2.** The three empties never collapse into each other: layer unavailable,
  layer consulted and nothing applies, and a real zero.
- **E3.** A number is finite and real: no NaN, no ±infinity, no `bool` passing as a
  number. Presence is tested with `is None`, never truthiness, so `0` and `0.0`
  count as values.
- **E4.** Statistic and units are present exactly when a numeric value is, and each
  comes from a closed set, not free text.
- **E5.** The layer key is matched whole-string against the name grammar: no empty
  string, no trailing newline, no spaces, no `@version` half. The record still says
  which layer version answered, in another field or one level up.
- **E6.** Positional error and its basis travel together, in both directions. The
  figure is finite and not negative, and its unit is stated.
- **E7.** `detail` holds JSON values only, at any depth, with no NaN or infinity, on
  both input paths: Python objects and JSON text.
- **E8.** The round trip is lossless in Python mode and in JSON mode, including for
  a record with no value.
- **E9.** Closed, locked and strict: unknown fields rejected, record frozen, no
  silent coercion (`"3"` never becomes `3.0`). Field names, types and optionality
  match the spec's table, and a test holds the two together.
- **E10.** Never does I/O, never reads the clock or the environment, never mutates
  the caller's input. Bad input always surfaces as a `ValidationError`, never a
  bare `TypeError`, `KeyError` or `AttributeError` from inside a validator.

### `tests/contract/test_answer.py`

- **E11.** Every rule in `answer.py` has a test that accepts and a test that
  rejects. A both-directions rule has one per direction. The measure is branch
  coverage, not line coverage.
- **E12.** A reject test pins which rule fired (error type, `loc`, or a message
  fragment), not only that something raised.
- **E13.** Boundaries are tested by name: `0`, `0.0`, `-0.0`, negative, `True` and
  `False`, NaN, `inf`, `-inf`, empty string, `None`.
- **E14.** Both input paths are tested where they differ: Python objects through
  the constructor or `model_validate`, JSON text through `model_validate_json`.
- **E15.** A round trip is tested for one record of each kind: numeric value,
  non-numeric value, and each no-value verdict.
- **E16.** Layer-key tests include the regex traps: trailing `\n`, empty, leading
  or trailing space, a key with `@version`, wrong case, non-ASCII.
- **E17.** Cases are table-driven: `pytest.mark.parametrize` rows with ids, one
  valid baseline built in one place, and each test changes one thing.
- **E18.** Tests are hermetic and deterministic: no network, files, clock or
  randomness, no order dependence, no test without an assertion. Frozen and
  extra-forbid are asserted, not assumed.
- **E19.** Tests import from the public surface (`onebigmap.contract`), and reach
  for a private name only with a stated reason.

## Compared to actual

Compared on 2026-10-06 against the two files as committed in `2334a66` (repo at
`beb8cbd`), the interface spec, design.md and the sprint file. "Tested" means run today on Python 3.14.4 and Pydantic 2.13.5, in a
scratch folder outside the repo.

- Status is one of: met · met elsewhere · partly · gap · n/a by design.
- Found by says who surfaced the finding: human (the `g-` note), review agent, spec,
  or tool (the suite, coverage, a probe or a mutation run).
- Lands in names where the finding went. Decide and Agent are sections of
  `r-faab97-a-foundation-layer-answer.md`. Exercise and Learn are in the maintainer's
  teaching notes.

| E# | Status | Evidence | Found by | Lands in |
|---|---|---|---|---|
| E1 | partly | Forward half met: `answer.py:82`, rejected for all four verdicts at `test_answer.py:76-81`. Reverse half is n/a by design: the spec's `value` row allows null under a measured verdict when a proximity layer finds nothing, and `fail` with a null value validates (tested). | spec | Learn |
| E2 | met | Eight verdicts keep the empties apart (`enums.py:6-21`; design.md, Why `unknown`, `unavailable` and `not_evaluated` are different verdicts). Zero is a value: every presence test is `is None`, and `(0.0, "min", "m")` is accepted at `test_answer.py:98`. | — | — |
| E3 | met | `strict=True` and `allow_inf_nan=False` on the base (`fields.py:37-43`). `NaN`, `Infinity`, `-Infinity` and `1e400` in JSON text are rejected for `value`, `resolution_m` and `positional_error_m` (tested). A bool is rejected (`test_answer.py:58-62`). Python input is looser: a strict `float` takes anything with `__float__`, so `np.int64(640)` becomes `640.0` and `np.bool_(True)` becomes `1.0` (tested). | tool | already tracked: [s-4b092b] leg c Watch. Agent: `stack:` line |
| E4 | met | `answer.py:86-100`, closed sets in `enums.py:24-42`. Accepted pairs at `test_answer.py:93-107`, rejected at `:111-126`. | — | — |
| E5 | partly | Key: met. `LayerKey` is the grammar's name half under Pydantic's regex, where `$` is the true end (`fields.py:57-68`); traps rejected at `test_answer.py:247-252`. Version: gap. `Layer.version` is in the cache key only (spec, Cache). No field of LayerAnswer or Dossier carries it. | review agent | Decide D15 |
| E6 | partly | Pairing met both ways (`answer.py:101-104`, `test_answer.py:173-185`). The unit is in the field name, and the base config keeps it finite. Sign: gap. `-5` and `0` validate with a basis (tested). | tool | Decide D14 |
| E7 | met | `dict[str, JsonValue]` plus `_detail_is_finite` (`answer.py:62-78`). Python path at `test_answer.py:286-306`, JSON path at `:309-321`. An overflowing literal, `1e400`, is caught too (tested). | — | — |
| E8 | partly | JSON round trip of the spec example: `test_answer.py:26-28`. Categorical, `unknown` and `unavailable` records round-trip equal in both modes (tested), but no test says so. | tool | Agent: test fix, with E15 |
| E9 | partly | Extra keys rejected (`test_answer.py:50-52`); strict (`:58-67`, `:329-332`). Frozen blocks assignment (tested) but is asserted for Parcel only (`test_parcel.py:347`). Frozen is shallow: `detail` and `caveats` change in place, and `model_copy(update=...)` skips every rule (tested). Spec table: met elsewhere, `test_spec_tables.py` compares names and nullability, not types. | tool | Agent: Watch for [s-2dd81c], test fix. Exercise X3 |
| E10 | met | No I/O, clock or environment in the file. Deep nesting, a dict that contains itself, a non-dict and broken JSON all raise `ValidationError` (tested). | — | — |
| E11 | partly | This file alone gives `answer.py` 100% line and 100% branch coverage: 55 statements, 34 branches (tool). Six one-line changes to `answer.py` still pass all 368 tests (mutation table below). | tool | Agent: test fixes. Exercise X1 |
| E12 | partly | Most reject tests pass a message fragment to `match`. Two fragments pin nothing: `"value"` (`:62`) matches every Pydantic error, whose text always holds `input_value=`; `"layer"` (`:252`) matches every cross-field error, whose text quotes the record from `{'layer': ...` (both tested). Nine `rejects()` calls pass no fragment. Two of those can't fail for the reason they name: a blank `value` (`:70-73`, `:238-244`) is also rejected by the categorical rule, so M2 survives. | tool | Agent: test fix. Exercise X2 |
| E13 | partly | By name: `0.0` (`:98`), `True` and `False` (`:58`), `NaN` (`:360-368`), `""` and `"   "` (`:238`), null (`:102`). Missing: a negative number, `-0.0`, infinity outside `detail`. | review agent | Decide D14 for negatives |
| E14 | partly | `detail`: both paths. The three number fields: Python path only, under a comment that says JSON can't carry NaN (`:362`). `json.dumps` writes `NaN`, and Pydantic's parser reads it (tested). | tool | Agent: test fix |
| E15 | gap | One round trip, of the numeric spec example (`:26-28`). `unknown`, `not_evaluated` and `not_applicable` are never accepted in this file: applying the `unavailable` rule to all four passes its 102 tests (M7). `test_dossier.py` catches that by accident. | tool | Agent: test fix |
| E16 | met | `"Slope"`, a space, a trailing hyphen, `"slope@1"` and `"flood\n"` (`:247-252`); empty and blank (`:238-244`). Non-ASCII: met elsewhere. `test_fields.py:82-86` holds the pattern equal to a typed copy of the spec's grammar, which spells `[a-z0-9]`, and `slöpe` and an Arabic-Indic digit are rejected (tested). | — | — |
| E17 | met | Parametrized throughout, with ids where a value has no readable repr (`:294`, `:313`). One baseline, the `answer_json` fixture (`conftest.py:50-79`). It equals the spec's example today (tested), and no test holds the two together. | review agent | Agent: test fix |
| E18 | partly | Hermetic: no network, files or clock. Every test asserts or expects a raise. Extra-forbid is asserted (`:50-52`). Frozen is not asserted for LayerAnswer. | review agent | Agent: test fix |
| E19 | met elsewhere | This file imports from the submodules, which suits a module's own tests, and touches no private name. The package surface is checked by `test_loading.py::test_the_package_exports`. | — | — |

### Mutation runs

Each row is one line of `answer.py` changed in a scratch copy, then the whole suite
run against the copy. A change the suite still passes has no test that pins it.

| # | Change | Result |
|---|---|---|
| M1 | `:36` `is_numeric` loses `and not isinstance(value, bool)` | 368 pass |
| M2 | `:45` `value` takes any `str` in place of `NonEmptyStr` | 368 pass |
| M3 | `:105` `self.stale and not self.from_cache` becomes `self.stale != self.from_cache` | 368 pass |
| M4 | `:52` `source_date` takes any non-blank string in place of a `date` | 368 pass |
| M5 | `:58` `positional_error_basis` takes any non-blank string in place of the enum | 368 pass |
| M6 | `:57` `positional_error_m` is `float` only, so `30` becomes `30.0` | 368 pass |
| M7 | `:107` the `unavailable` rule applies to all four no-value verdicts | `test_answer.py` alone: 102 pass. Whole suite: 19 fail, all in `test_dossier.py` |
| controls | Thirteen more, at least one per rule: the null-value rule's `or` made `and`, a number allowed any statistic, a number without units, a string allowed any statistic, a string with units, `fullmatch` to `match`, the positional rule in one direction only, `detail` rejecting NaN but not infinity, the `detail` walk skipping lists, the no-value rule removed, `layer` any string, a blank caveat allowed, the `unavailable` caveat rule removed | each fails 1 to 5 tests in `test_answer.py` |

Twenty changes in all: thirteen caught, six missed by the whole suite (M1–M6), and one
missed by this file and caught by another (M7).

### Found in the code

Findings that no E-line predicted.

| N# | Finding | Evidence | Found by | Lands in |
|---|---|---|---|---|
| N1 | `pass`, `flag` and `fail` validate with `rule: null`, and `info` validates with a rule. | Tested. Spec: `rule` is "the comparison that decided the verdict", and the metric table under Threshold file format says "none (`info`)" | review agent, spec | Decide D12 |
| N2 | An `unavailable` answer validates with `from_cache: true`, and with `stale: true` on top. | Tested. Spec, Freshness classes: "Stub answers and `unavailable` answers are never cached" | spec | Decide D13 |
| N3 | `resolution_m` of `0` or `-10`, a `fraction` of `1.5` or `-0.2`, and `-40` acres all validate. | Tested. Precedent: both acreages greater than 0 (`f80de8f`). Conventions: an absent value is null, never `0` | tool | Decide D14 |
| N4 | `_UNAVAILABLE_METHOD` reads as "a method that is unavailable". Its pattern, `\S+`, accepts `ReadTimeout('')`, `'features'` and `503`. | `g-` note; tested | human, tool | Agent: rename, comment and tighten. Say no if a dotted name such as `httpx.ReadTimeout` should pass |
| N5 | `is_numeric` is public by its name and used only at `answer.py:89`, where its bool check can't fire. `formats.py:28` holds a second copy of the guard. | Searched `src` and `tests`; M1 | human, tool | Decide D16 |
| N6 | `model_copy(update={"stale": True})` returns `stale: true, from_cache: false` with no error, and the copy shares `detail` and `caveats` with the original. | Tested. Pydantic docs: the update data is not validated | tool | Agent: Watch for [s-2dd81c] leg b, `stack:` line. Exercise X3 |
| N7 | The spec doesn't say what `rule` reads when a proximity layer finds nothing. The verdict is evaluated, the value is null, and the `rule` format needs a value. | Spec, Distance keys and `rule` text | spec | Agent: Watch for [s-4b092b] leg a. Tied to D12 |
| N8 | The sprint's Follow-up list shows D1, D4, D5 (two lines), D8, D10 and D11 unticked. HEAD has them. | `sprint-faab97-foundation.md:71-79`. Read here: D4, D5, D10 and D11 in the two files under review. Searched only: D1 and D8 | review agent | Agent: TURN 1, verify and tick |
| N9 | `_rules` raises on the first broken rule, so a record that breaks three cross-field rules reports one. It doesn't run while any field fails. | Tested | tool | Learn. Handled by design |
| N10 | `test_layer_is_a_registry_key` checks the key's grammar. Membership in a registry can't be checked until leg e builds one. | `test_answer.py:247-258` | review agent | Learn |
| N11 | A stale answer validates without the "Served past its cache lifetime" caveat. | Tested. Handled by design: design.md, Why two timestamps, puts the fact in the `stale` field so a caveat's wording isn't a contract. [s-2dd81c] leg b adds the caveat | spec | none |
| N12 | Leg a's first Done-when box, the clean clone, is still open, and its note counts 214 tests where the suite now has 368. | `sprint-faab97-foundation.md:20-21` | review agent | already tracked: [s-faab97] leg a Done-when |

### Intent pass

The prompt's memory tools (`memory_read`, `conversation_search`, `recent_chats`) don't
exist in this harness, and its memory folder is empty, so no memory was read. Intent
came from `docs/ESSAY.md` and design.md instead. Two gaps of intent, both in Decide:

- ESSAY.md says every answer carries "the rule that produced the verdict". The record
  doesn't require one (N1, D12).
- design.md says "A verdict is reproducible or it is not evidence." A saved dossier
  doesn't hold the layer version that produced each answer (E5, D15).

### Process notes

Where the review prompt got in the way. Each is a candidate `kit:` item.

- K1. The memory guards name tools this harness doesn't have, so the guard can't be
  followed as written and the intent pass has nothing to read.
- K2. [t-b6ac9f] says "record who found each finding" was added to the review prompt.
  The prompt used here doesn't carry it. The Found by column above does it anyway.
- K3. The prompt doesn't say whether EXPECT is written before or after reading the
  file under review. Here it was written before, which is the blinder reading.
- K4. Step 2 still holds the open question about how to mark expectations. The table
  above is the answer that was agreed.
- K5. The prompt says "one commit". These two files span five. The review took HEAD.
- K6. The template numbers nothing. This leg's earlier reviews took D1–D11, C1–C8 and
  F1–F10, and the sprint file cites them, so new IDs continue those series.
- K7. Found while compiling the checklist: "docs before code" and a test that reads
  the spec's tables make a red window. The spec edits for D15 fail four tests in
  `test_spec_tables.py` until the fields land. The checklist names them.
