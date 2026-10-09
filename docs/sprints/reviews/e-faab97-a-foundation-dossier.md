# Expectation Notes

e-faab97-a-foundation-dossier.md

## Expect -- write first and freeze

Written before opening the four files under review. What I had read: the g- note, the
commit subjects from pre-flight, stack-notes (`pydantic.md`, `python.md`), and the review
templates. Nothing else in this repo.

Compared on 2026-10-08 against the four files at `0fdcb50`, the interface spec, design.md
and the sprint file. The last commit to touch any of the four is `d35da22`. "Tested" means
run that day on Python 3.14.4, Pydantic 2.13.5 and pytest 9.1.1, in a scratch copy outside
the repo. A "control" is a planted defect that the suite caught. D, F, C and P numbers
point into `r-faab97-a-foundation-dossier.md`, beside this file.

### `dossier.py` (`src/onebigmap/contract/dossier.py`)

Expected: 2026-10-08 · Compared: 2026-10-08

| E# | Expect | Status | Evidence | Found by | Lands in |
|---|---|---|---|---|---|
| E1 | The worst verdict is picked by an explicit ranking tuple, never by `max()`, `sorted()` or `<` on the enum. | met | `dossier.py:25-32` ranks with the tuple. Flag before fail, and `max()`, each fail tests (controls). `min()` passes all 469, because `fail`, `flag` and `pass` happen to sort alphabetically in rank order (M1) | — | — |
| E2 | The ranking names every `Verdict` member exactly once, and an unranked new member fails loudly. | n/a by design | Spec, Verdicts: `worst_verdict` "ignores the other five". design.md, Why there is no single overall verdict. A ninth verdict still fails loudly: `test_dossier.py:91-93` lists the eight, and `:86-88` holds the ranked three to `RULE_VERDICTS` | — | — |
| E3 | Nothing judged never reads as a pass: `worst_of` of nothing, a dossier with no parcels, and a parcel with no answers each give an error or a named non-pass result. | partly | `worst_of([])` is null (`test_dossier.py:74`). No parcels is rejected (`:166-168`). A parcel with no answers is the assembler's rule, not the model's (spec, The Dossier object, first bullet). An empty `answers` list validates, with a null `worst_verdict` and eight zeros (tested), and no test says so (M2) | tool | F32 |
| E4 | A helper that takes an `Iterable` reads it once, so a generator gives the same result as a list. | met | `dossier.py:31` (one `set()`), `:38` (one loop). Every `worst_of` case passes a generator (`test_dossier.py:83`). A generator read a second time gives null, or eight zeros, with no error (tested). That is the caller's trap; N5 covers saying so | — | — |
| E5 | The counts name every verdict, zeros included, in a fixed order, and add up to the number of answers counted. | met | `dossier.py:35-40`. `test_dossier.py:91-98`, `:104-111`. Alphabetical keys, a count stuck at 1, and comparing only the non-zero counts each fail tests (controls) | — | — |
| E6 | Derived values (worst verdict, counts) can't be set from input: a payload whose derived value disagrees with its records is rejected, not trusted and not silently dropped. | met | `dossier.py:95-105`. `test_dossier.py:129-160`. Removing either check, or skipping an explicit null, fails tests (controls). The error names no field: its `loc` is `()` (tested). One hole, under two other key names: N3 | — | — |
| E7 | A dossier loads back from its own JSON as an equal object, computed keys included. | partly | The JSON text is equal (`test_dossier.py:119-121`). The objects aren't. A dossier loaded without the derived keys is not `==` to the same dossier loaded from its own dump, in JSON or in Python mode, because the two `*_given` fields differ (tested). Parcel and LayerAnswer do compare equal after a round trip (tested) | tool | D19 |
| E8 | Records agree with each other: no duplicate parcel, at most one answer per parcel and layer, and every answered layer is one the dossier declares a version for. | partly | One answer per layer and parcel: met (`dossier.py:114-117`, `test_dossier.py:176-185`). Duplicate parcel: gap. The same parcel twice validates, and an aggregate on top of it (tested). Layer versions: n/a by design. Each answer carries its own `layer_version` (D15), and the dossier declares no layer list. One layer answering with two versions validates (tested) | review agent, tool | D18 |
| E9 | The model is strict, forbids extra keys and is frozen, like its siblings, and checks across fields only in a `mode="after"` validator. | met | The config is inherited from `ContractModel` (`fields.py:37-43`). Both model validators are `mode="after"` (`dossier.py:95`, `:107`). Turning strict off fails 16 tests (control). How much of this the file's own tests assert is E24 | — | — |
| E10 | Nothing validated can be changed afterward so that an invariant or a derived value goes stale; a frozen model can still hold a mutable `list`. | partly | Derived values can't go stale: both are recomputed on every read (`dossier.py:85-93`). The rules can be broken. `dossier.answers.append(...)` and `dossier.parcels.clear()` succeed with no validator run, and the result dumps JSON its own model rejects (tested). [t-06dd86] tracks this for LayerAnswer's `detail` and `caveats` only | tool | D20 |

### `__init__.py` (`src/onebigmap/contract/__init__.py`)

Expected: 2026-10-08 · Compared: 2026-10-08

| E# | Expect | Status | Evidence | Found by | Lands in |
|---|---|---|---|---|---|
| E11 | Every name in `__all__` is bound in the package, with no duplicates, so `from onebigmap.contract import *` can't fail. | met | 17 names, no duplicates, sorted (tested). `test_loading.py:29-31`. An import dropped with its name left in `__all__`, and an unbound name added, each fail it (controls) | — | — |
| E12 | Every public name in the contract modules is exported, or left out on purpose, and a test pins the list so a new model can't be forgotten. | partly | 17 names are exported and 27 public names aren't (tested). Nothing says which were left out on purpose. The five spec-table models are pinned by `test_spec_tables.py:23`, which imports them from the root (M12). The other twelve aren't: `Verdict` or `format_number` can leave the root with all 469 tests green (M9–M11) | review agent, tool | D22 |
| E13 | Nothing private or third-party is exported; `__all__` is the contract's own surface. | met | Each of the 17 is defined in a contract module, and none starts with `_` (tested) | — | — |
| E14 | Importing the package does no I/O and pulls in nothing beyond the standard library, Pydantic and its own modules. | met | A fresh interpreter that imports the package loads Pydantic and its four dependencies, and no network, database or process module (tested). No module body reads a file, the clock or the environment | — | — |
| E15 | There is no import cycle: contract modules import each other by module (`.fields`), never from the package root. | met | Every sibling import names the module, such as `onebigmap.contract.fields`, and none imports the root (searched `src`). The graph runs one way: `enums` → `fields` → `geojson` → `parcel` → `answer` → `dossier` | — | — |
| E16 | The docstring says what the package is, that callers import from the root, and what the loading rule is. | partly | What the package is, and the loading rule: met (`__init__.py:1-8`). How callers import: not said. The one caller outside the package imports from a submodule (`parcels/base.py:15`). The sprint file sends legs d and e down both paths: `contract.unit_of()`, and `NAME_PATTERN` in `onebigmap.contract.fields` | review agent | D22 |

### `test_dossier.py` (`tests/contract/test_dossier.py`)

Expected: 2026-10-08 · Compared: 2026-10-08

| E# | Expect | Status | Evidence | Found by | Lands in |
|---|---|---|---|---|---|
| E17 | Every line and branch of `dossier.py` runs under this file alone. | met | 100% of lines and of branches: 58 statements, 18 branches (tool) | — | — |
| E18 | Every rule in `dossier.py` has a test that fails when the rule is removed or loosened. | partly | 37 changes to `dossier.py`: 28 fail a test in this file, and 9 pass all 469. Three of the nine change no outcome (M1, M7, M8). Six are gaps: an empty `answers` list (M2), the dossier's own `threshold_set` grammar (M3), three keys that could become optional, one of them with a clock default (M4–M6), and summaries that pool one parcel's answers only (M13) | tool | F32 |
| E19 | Every rejection test asserts the specific error (location, type or message), so it can't pass for an unrelated one. | partly | Three `rejects` calls pass no match (`test_dossier.py:160`, `:168`, `:273`). Four match on a bare field name (`:148`, `:154`, `:215`, `:225`) | tool | already tracked: [s-faab97] leg a Follow-up, last line. F38 does this file's half |
| E20 | Each rejection test changes one thing from a baseline that another test proves valid. | met | `dossier_json` loads at `test_dossier.py:104-111`, the two-parcel record at `:248-249`, and `aggregate()` at `:252-254`. One test brings its own aggregate payload (`:218-225`). Removing its rule does fail it (control), so that payload is valid today | — | — |
| E21 | `worst_of` is tested where rank order and alphabetical order disagree, in more than one input order, on empty input and on a generator. | met | `test_dossier.py:71-83`: empty input, five unranked verdicts, and every case through a generator. `[pass, flag]` separates the ranking from `max()` (control). Nothing can separate it from `min()` (M1). Input order can't matter, because `worst_of` builds a set | — | — |
| E22 | Counts are tested with a verdict that never occurs (zero present) and with mixed verdicts (sum equals total). | met | `test_dossier.py:91-98`, and the whole dict at `:104-111`: `pass` 1, `flag` 1, `not_evaluated` 2 and five zeros | — | — |
| E23 | JSON text is tested as well as Python input: a round trip, and a forged derived value. | partly | JSON text: met. Every test loads through `model_validate_json` (`test_dossier.py:20-21`), with the round trip at `:119-121` and forged values at `:129-160`. Python input: no test. A Dossier built from Python objects derives the same fields, and rejects a `worst_verdict=` that disagrees (tested). The assembler in [s-2dd81c] leg a builds every Dossier that way | review agent | F33 |
| E24 | Strictness is tested: an extra key, a wrong type and assignment to a built instance each fail. | partly | Aggregate: an unknown key and a float count are rejected (`test_dossier.py:257-273`), and a `true` count (`:157-160`). Dossier: no test passes an unknown top-level key. Frozen is asserted for Parcel (`test_parcel.py:347`) and LayerAnswer (`test_answer.py:103`), not here | review agent | F34 |
| E25 | Tests share no mutable state and don't depend on order; fixtures build fresh objects. | met | Every fixture is function-scoped (`conftest.py:17`, `:50`; `test_dossier.py:50`, `:188`, `:231`), and `SQUARE` is deep-copied. `answers[0]` is the `answer_json` object itself, and the `flagged` and `stub` copies share its `detail` dict. That is harmless while tests replace keys and none edits a nested value in place | — | — |
| E26 | A reader can tell from each test's name or docstring which rule it pins. | met | Each name states its rule, under five comment headings. One name says more than its test: `test_assembled_at_must_be_utc` (`:276`) checks a naive datetime only. Another offset is met elsewhere (`test_fields.py:67-71`) | — | — |

### `test_loading.py` (`tests/contract/test_loading.py`)

Expected: 2026-10-08 · Compared: 2026-10-08

| E# | Expect | Status | Evidence | Found by | Lands in |
|---|---|---|---|---|---|
| E27 | The loading rule is shown both ways: the allowed way loads, and the disallowed way fails with a specific error. | met | `test_loading.py:12-21`. Turning strict off on the base model fails `:17` (control) | — | — |
| E28 | The sample payload has the fields where the rule matters (a date, an enum, a tuple, a nested model); strings and ints alone would prove nothing. | partly | The two fixtures hold all four kinds the docstring names. Parcel fails on a date, a datetime and five tuples; LayerAnswer on three enums and a datetime (tested). The test asserts one message each. `match="valid date"` also matches "valid datetime", so the date claim isn't pinned apart from the datetime, and tuples aren't asserted at all | tool | F35 |
| E29 | Every model exported from `onebigmap.contract` is held to the rule, by looping over the exports, not by one sample. | met elsewhere | The rule binds callers, not models, so there is nothing per model to loop over. It is one base setting (`fields.py:38`), shown here on two records, and carried to the callers as Watches in [s-8df673] leg b and [s-2dd81c] leg b | — | — |
| E30 | It imports only from the package root, and checks that every `__all__` name resolves. | met | `test_loading.py:8-9`, `:29-31` | — | — |
| E31 | It names where the rule is written down, so the test and the prose can't drift apart. | met | `test_loading.py:1` names the package docstring. The rule is at `__init__.py:3-7`, and in the sprint file's Decisions (2026-10-02) | — | — |

### Found in the code

Findings that no E-line predicted.

| N# | Finding | Evidence | Found by | Lands in |
|---|---|---|---|---|
| N1 | A dossier validates with parcels in two counties and one `region_digest`, and a test asserts it. | Tested; `test_dossier.py:188-204`. Spec, Parcel identity: "Every route and CLI command works in one county." HTTP API: "all in `county`". A region file names one county, and `region_digest` is one file's digest. README, Non-goals: multi-county data. The D15 review note says "A dossier is one county". The spec's Dossier section never says it | review agent, spec | D17 |
| N2 | Every `aggregate` field is defined as a function of `parcels` and `answers`, and nothing compares them. | Tested, on two 640.48-acre parcels with one owner: a total of 5.0, 0.0 or -1.0 acres, `distinct_owners: 99`, and a `worst_verdict_by_layer` that contradicts the answers or names a layer no answer has, all validate. The totals carry no `gt=0` and no `Unit.ACRES`, unlike Parcel's acreages. NaN and infinity are rejected. No tracker says to check it once Option B computes it | tool, spec | D21 |
| N3 | JSON input may carry the keys `worst_verdict_given` and `verdict_counts_given`. Their values are dropped with no error, whatever they hold. Python input rejects the same keys as extra. | Tested, and reproduced on a two-field model, on Pydantic 2.13.5 and pydantic-core 2.46.5. Nothing wrong enters the model. Pydantic's alias page doesn't describe it, and a search found no upstream issue | tool | P12 |
| N4 | The two fit errors name the layer and not the parcel: "answer slope names a parcel not in parcels". A dossier holds up to 50 parcels. | `dossier.py:113`, `:116`; tested | review agent | F36 |
| N5 | The module docstring is one line. It names the object, and doesn't say what the file builds, in what order, or why two fields exist only for input. Nothing says `worst_of` and `count_verdicts` read their iterable once. | `dossier.py:1`, `:29-40`. The `g-` note asks for a docstring like `fields.py:1-12`, and for docstring guidance in the kit | human | F31, P14 |
| N6 | The serialization schema says `worst_verdict` is any of the eight verdicts, or null. The spec says `pass`, `flag`, `fail` or null. | Tested. A return type naming the three ranked members makes the schema exact and keeps the suite green (tested). [s-8fc4a3] leg a publishes this schema as OpenAPI | tool | F37 |
| N7 | `plan.md` lists [s-faab97] as `planned`. The sprint file says `in progress`, and leg a is handed off. | `docs/sprints/plan.md`, Order table; `sprint-faab97-foundation.md:4`, `:17` | review agent | P15 |
| N8 | A `parcel_id` loads from more shapes than the spec gives. Python input: a list, a tuple or a dict. JSON input: an array, or an object of its two field names. The package docstring says strict Python input rejects "the arrays it uses for tuples". | Tested, after TURN 2. A NamedTuple field isn't held to strict mode for its container, and a plain `tuple[...]` field is. Its two strings stay strict. Spec, LayerAnswer table: `[county_fips, apn_normalized]`. The JSON Schema says array only. Pydantic's conversion table didn't render when checked | coding agent (its note under F35), then tool | D23, F42, P23 |
| N9 | The sprint file's Decisions line on the derived fields says the two input-only fields "carry what the input said to an `after` validator". D19 makes that false. The checklist reworded the line's neighbour at `:51` and missed this one. | `sprint-faab97-foundation.md:61`; the coding agent's note under F40 | coding agent | P24 |
| N10 | The import walk that D22 added passes `from onebigmap.contract import fields`. The line comes from the root, then reaches every name in a submodule, though the docstring says "`__all__` is the list". | Tested, after TURN 6: planted in `parcels/base.py`, it leaves all 490 tests green. The coding agent's note under F42 | coding agent, then tool | F43 |
| N11 | Two more schemas name all eight verdicts where the model takes three: the aggregate's `worst_verdict_by_layer` values, in both schema modes, and the dossier's input key `worst_verdict`, in the validation schema. F37 narrowed only the computed field. | Tested, after TURN 6. A schema annotation on `RankedVerdict` fixes all three with no change to validation. Making it a `Literal` would take a plain `"pass"` in Python mode, which the strict enum refuses. The coding agent's note under F37 | coding agent, then tool | F44 |

### Mutation runs

Each row is one change to a scratch copy, then the whole suite run against the copy. A
change the suite still passes has no test that pins it. Line numbers are `dossier.py`'s
unless the row names another file.

| # | Change | Result |
|---|---|---|
| M1 | `:32` `worst_of` picks with `min()` | 469 pass. No input can tell the two apart: the three values sort alphabetically in rank order |
| M2 | `:72` `answers` needs at least one item | 469 pass |
| M3 | `:73` the dossier's `threshold_set` takes any string | 469 pass |
| M4 | `:76` the `aggregate` key may be omitted | 469 pass |
| M5 | `:77` `assembled_at` defaults to the clock when omitted | 469 pass |
| M6 | `:72` the `answers` key may be omitted | 469 pass |
| M7 | `:78` the `worst_verdict` input takes any verdict | 469 pass. The agreement check rejects the same inputs, and only the error differs |
| M8 | `:81` a `verdict_counts` input may be negative | 469 pass, for the same reason |
| M9 | `__init__.py:20` `"Dossier"` leaves `__all__`, import kept | 469 pass |
| M10 | `__init__.py` `Verdict` leaves the root: its import and its `__all__` entry | 469 pass |
| M11 | `__init__.py` `format_number` leaves the root the same way | 469 pass |
| M12 | `__init__.py` `Dossier` leaves the root the same way | `test_loading.py` alone: 4 pass. Whole suite: a collection error in `test_spec_tables.py` |
| M13 | `:88`, `:93` both summaries read the first parcel's answers only | 469 pass. Added at TEACH, while tracing the spec's rules to tests: "pool every answer in the dossier, across parcels" has no test |
| controls | Thirty-one more. `dossier.py`, 28: flag ranked before fail; `max()`; a `pass` default for nothing ranked; alphabetical count keys; a count stuck at 1; `_ranked` accepting any verdict; six loosened Aggregate types; `parcels` allowed empty; each digest any string; `assembled_at` a plain datetime (added at TEACH); an input-only field serialized; an explicit null not compared; each agreement check removed; counts compared on non-zero entries only; the orphan, duplicate-answer and threshold-set checks removed; one answer per layer across all parcels; a null answer `threshold_set` rejected; an aggregate allowed for one parcel, and never allowed. `__init__.py`, 2: an import dropped with its name left in `__all__`; an unbound name added. `fields.py`, 1: strict turned off | each fails 1 to 16 tests |

44 changes in all: 31 caught, 12 missed by the whole suite (M1–M11 and M13), and 1 missed
by this file's tests and caught by another (M12). Three of the 12 change no outcome (M1,
M7, M8).

Planted again at `79cedad`, after TURN 2 added its tests: M2 to M6 and M13 each fail a
test now, and the suite stands at 483 passed. C13 repeats this on the finished code.

C13 run early at `752731b`, after TURN 6, with the suite at 490 passed: 19 of 20 plants
fail a test. The one that passes is the root import in N10, which F43 closes. Coverage of
`dossier.py` from `test_dossier.py` alone is still 100%: 74 statements, 22 branches.

C13 at `3212eb0`, the finished code, with the suite at 491 passed: 21 plants, and every
one fails a test. That includes the two rows added for F43 and F44.

C13 once more at `8406f42`, after the comment, docstring and README follow-ups: the same
21 plants, and every one fails a test. The suite is at 491 passed, and `dossier.py` is at
74 statements and 22 branches, all covered.

### Intent pass

The prompt's memory tools don't exist in this harness, and its memory folder is empty, so
no memory was read (already tracked: [h-26a1ca]). Intent came from `README.md`,
`docs/ESSAY.md` and design.md. Three gaps of intent:

- design.md, commitment 3: "each dossier names its threshold and region files by digest, so
  two saved dossiers can be compared". Two saved dossiers do compare equal. A saved one
  and a freshly assembled one don't, though their JSON is identical (E7, D19).
- README's Non-goals rule out multi-county data, and the spec scopes every route to one
  county. The model and one test accept a two-county dossier (N1, D17).
- No project doc says in plain words what a dossier is. README uses the word once, in the
  source tree. ESSAY.md and the field guide never use it. implementation-plan.md has one
  line: "every answer for a set of parcels, with verdict counts." The `g-` note reached
  that definition by reading the code. This one lands in the teaching notes, as a field
  guide candidate.

### Process notes

Where the review prompt or its templates got in the way. Each is a candidate `kit:` item
(P13).

- K1. The sample row in `e-template.md` has one more cell than its header: it ends
  `| pending | | | ||`.
- K2. The template's Fields text sends later ideas to "Found in the code", and the template
  has no such heading. It has none for the intent pass or for these notes either. This
  file adds all three, as the previous `e-` file did.
- K3. Exercises have two homes. The `r-` template has an Exercises section, and the prompt
  and the `l-` template put them in the teaching file. The teaching file is outside git
  here, so a tracked `r-` file can't point at it.
- K4. "Lands in" has no value for a closed row that is worth teaching. The previous `e-`
  file wrote "Learn". This one writes `—` and leaves teaching to the `l-` file.
- K5. The template wants `F#`, `C#` and `P#` in "Lands in" at COMPARE. The prompt compiles
  the Agent Checklist at step 5, after the decisions. Here the IDs for items that wait on
  no decision were reserved at step 3.
- K6. Already tracked in [h-26a1ca]: the memory tools this harness lacks, whether EXPECT
  comes before or after reading the file (before, here), and the open question in the
  prompt's step 2, which the template now answers.
