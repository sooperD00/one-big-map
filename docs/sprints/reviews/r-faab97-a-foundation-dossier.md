# Review Notes

r-faab97-a-foundation-dossier.md

Review of `src/onebigmap/contract/dossier.py`, `src/onebigmap/contract/__init__.py`,
`tests/contract/test_dossier.py` and `tests/contract/test_loading.py`, leg a of [s-faab97],
on 2026-10-08. The repo was at `0fdcb50`. All four files came from `706f270`, and the last
commit to touch any of them is `d35da22`.

- Evidence for every item is in `e-faab97-a-foundation-dossier.md`, beside this file. E, N
  and M numbers point into it.
- "Tested" means run that day on Python 3.14.4, Pydantic 2.13.5 and pytest 9.1.1, in a
  scratch copy outside the repo. Nothing in the repo's source or tests changed.
- IDs continue this leg's series. D1–D16, C1–C12, F1–F30 and P1–P11 belong to this leg's
  earlier reviews, and the sprint file cites them.
- This file holds the decisions. The Agent Checklist is compiled in full once they are
  answered. Until then it lists the items that wait on no decision.

## Vocabulary

RNU = Read and Understand
`[r]` = a reminder of a command expected to be *r*epeated during the review process
`[c]` = a marker that shows that the item was conceived here, but *c*aptured in the
  place it should be done (housekeeping, techdebt, a sprint)
`[!]` = there's an issue, had to stop. Help needed. (usually spawns a separate or
    nested item tree).

## Decide

None of these blocks the demo, and none blocks leg a's handoff. The demo is one parcel in
one county, and every case below needs two parcels, a hand-built record, or a comparison
that no code makes yet. Each decision says which leg it should be settled before. A yes to
D17 or D18 is a spec edit first, then code.

- [ ] **D17.** Decide: does a dossier hold parcels from one county only? My
      recommendation: yes, said in the spec's Dossier section and enforced by the model,
      because a dossier carries one `region_digest`, a region file is one county, and
      every route already works in one county.
  - Status: check before [s-2dd81c] leg a, which builds the first Dossier.
  - Evidence: N1. Two project documents disagree today.
    - The D15 note in `r-faab97-a-foundation-layer-answer.md` says "A dossier is one
      county", and rests the single `region_digest` on it.
    - `test_one_apn_in_two_counties_is_two_parcels` asserts that a two-county dossier
      validates. F10 in `r-faab97-a-foundation-fixes.md` added it to test the APN
      collision, and said to stop and report if the model couldn't hold two counties.
  - What a no means: a dossier may span counties. Then one `region_digest` can't be "the
    same value as in the Cache key" for every answer, and the spec needs a digest per
    region.
  - If yes, the collision stays tested. `test_the_same_apn_in_another_county_is_not_the_parcel`
    still stops an answer for `("04021", "50385011")` from matching the `04013` parcel.
    The two-county test turns into a rejection test.
  - Tested: with the rule added, one test fails, `test_one_apn_in_two_counties_is_two_parcels`,
    and 468 pass.
  - Docs first: one bullet in the spec's Dossier section.

- [ ] **D18.** Decide: does the model reject the same parcel twice in `parcels`? My
      recommendation: yes, because a repeated parcel turns N=1 into N=2, which makes an
      aggregate legal and would count its acres twice.
  - Status: check before [s-2dd81c] leg a.
  - Evidence: E8. The same parcel twice validates, with or without an aggregate (tested).
    `dossier.py:109` already builds the set of parcel ids and never compares its size.
  - The route collapses repeated APNs (spec, HTTP API: "Duplicates collapse to one"). The
    model rule is a backstop behind the route, as the answer-to-parcel check is a backstop
    behind the assembler.
  - The line the spec already draws: the model checks what the record alone can show, and
    the assembler owns what needs the registry. A repeated parcel shows in the record
    alone.
  - Inside this one: one layer may answer with two `layer_version`s in one dossier
    (tested), and the spec is silent. I'd leave that out of the model. Each answer states
    its own version, so nothing is hidden, and the cache key includes `layer_version`, so
    an assembler can't produce the mix. Say no if the model should hold a layer to one
    version per dossier, as it holds answers to one `threshold_set`.
  - Tested: the parcel rule fails no existing test. The one-version rule fails none
    either.
  - Docs first: one sentence in the same spec bullet as D17.

- [ ] **D19.** Decide: should a dossier compare equal to itself after a round trip? My
      recommendation: yes, by checking each derived input in a field validator that stores
      nothing, because the Dossier docstring says the two `*_given` fields are "for that
      check only", and today they also decide `==`.
  - Status: check before [s-2dd81c] leg a, whose tests will compare dossiers, and
    [s-8fc4a3] leg a, whose tests read one back from a response.
  - Evidence: E7. A dossier loaded without the derived keys is not `==` to the same dossier
    loaded from its own dump, in JSON mode or Python mode. The two dumps are equal
    (tested). A second round trip is stable. Parcel and LayerAnswer compare equal after a
    round trip (tested).
  - No test fails today, because the round-trip test compares JSON text.
  - Why it bites: `assert Dossier.model_validate_json(response.text) == expected` fails
    for two records with identical JSON, and the failure doesn't say why.
  - Three ways. The first two were tested on a scratch copy with no test edited: 469 pass
    each, and both round trips then compare equal.
    1. Field validators. `worst_verdict_given` and `verdict_counts_given` each get a
       `field_validator` that compares the input with the value derived from
       `info.data["answers"]`, and returns None. `_derived_fields_agree` and its
       `model_fields_set` test go away. The error moves from the whole model (`loc` `()`)
       to the key that is wrong (`loc` `("worst_verdict",)`). It relies on `answers` being
       declared above the two fields. Four existing tests fail if that order breaks
       (tested).
    2. Clear after checking. Keep the model validator, and end it by setting both fields
       to None with `object.__setattr__`, since the model is frozen. Two lines. The error
       stays on the model.
    3. Leave it. Say in the docstring that `==` is not the comparison, and give both legs
       a Watch: compare dossiers by `model_dump()`.
  - Whichever way: the pattern came from stack-notes (pydantic.md, first note), so that
    note gains a sentence, through a `stack:` line.
  - Docs first: none. The spec's words don't change.

- [ ] **D20.** Decide: type `parcels` and `answers` as tuples now, or add them to
      [t-06dd86] and wait? My recommendation: tuples now, because the assembler is the
      only code that will build a Dossier from Python objects, and it isn't written yet.
  - Status: check before [s-2dd81c] leg a.
  - Evidence: E10. On a frozen Dossier, `dossier.answers.append(...)` and
    `dossier.parcels.clear()` succeed, and no validator runs. An appended `fail` answer
    for a parcel the dossier doesn't hold moves `worst_verdict` from `flag` to `fail`, and
    the dossier then dumps JSON that its own model rejects (tested).
  - [t-06dd86] defers the same problem for LayerAnswer's `detail` and `caveats`, because
    every layer passes those in. A Dossier has one builder.
  - Tested, with both fields typed `tuple[..., ...]`: all 469 pass with no test edited.
    `append` raises `AttributeError`. JSON input, JSON output and the JSON Schema are
    unchanged, `minItems: 1` included. Python callers must pass tuples: a list is rejected
    with "Input should be a valid tuple".
  - Open either way: `model_copy(update=...)` still skips every rule ([h-b5016f]), and an
    answer inside the tuple still has a `detail` and `caveats` that change in place
    ([t-06dd86]).
  - If no: [t-06dd86] gains the Dossier's two lists, and [s-2dd81c] leg a gains a Watch:
    collect answers in a list, build the Dossier once, and never append to a built one.
  - Docs first: none in the spec, where "list of Parcel" is still a JSON array. A Watch
    for [s-2dd81c] leg a either way.

- [ ] **D21.** Decide: hold `aggregate` to its dossier now, or file it for Option B? My
      recommendation: file it, because nothing computes an aggregate before Option B, a
      float sum needs an equality rule the spec doesn't have, and Option A may change what
      a row is.
  - Status: tech debt.
  - Evidence: N2. The spec defines every `aggregate` field as a function of `parcels` and
    `answers`: "Sum over parcels", "Distinct non-null `owner_name_normalized` values",
    "worst of `pass`, `flag`, `fail` across parcels". The model checks the shape only. A
    dossier of two 640.48-acre parcels validates with a total of 5.0, 0.0 or -1.0 acres,
    with `distinct_owners: 99`, and with a `worst_verdict_by_layer` that says `pass` where
    an answer says `flag` (tested).
  - The spec says of `worst_verdict` and `verdict_counts`: "if present, they must equal
    the derived values". It says nothing of the kind for `aggregate`.
  - If filed, one tech-debt item carries all of it: agreement with `parcels` and
    `answers`, `gt=0` and `Unit.ACRES` on the two totals as Parcel's acreages have, and
    the spec sentence. Its trigger is Option B turning aggregates on.
  - The other two answers: check it now, which is four comparisons and a rule for how two
    float sums compare; or reject any non-null aggregate until Option B, which is simplest
    but contradicts the spec's "For N>1 it is the object below".
  - Docs first: none if filed.

- [ ] **D22.** Decide: is the root of `onebigmap.contract` the one door for code outside
      the package? My recommendation: yes, with `__all__` as the list of what other
      packages may import, because legs b to e are about to write those imports, and the
      docs send them through two doors today.
  - Status: check before leg b. Leg c is the first that clearly needs contract types, to
    turn GeoJSON into shapely geometry.
  - Evidence: E12, E16. 17 names are exported, 27 public names aren't, and no rule says
    which is which. The one caller outside the package, `parcels/base.py:15`, imports
    `Parcel` from `onebigmap.contract.parcel`, though the root exports it. The sprint
    file's Watches cite `contract.unit_of()` and `onebigmap.contract.utc_now()` at the
    root, and `NAME_PATTERN` and `VERSION_PATTERN` in `onebigmap.contract.fields`.
  - Nothing pins the list. `Verdict` or `format_number` can leave the root with all 469
    tests green (M10, M11).
  - If yes:
    - The package docstring says it in one sentence.
    - `__all__` gains the names the plan already tells later legs to use: `ContractModel`,
      `NAME_PATTERN`, `VERSION_PATTERN`, and `RANKED_VERDICTS`, which the `Verdict`
      docstring points at.
    - `parcels/base.py` imports from the root.
    - One test holds every import from outside the package to the root. The contract's own
      modules, and their tests, keep importing by module.
  - If no: the docstring states the two-door rule that exists in practice. Objects, enums
    and helpers come from the root. Field types and patterns come from
    `onebigmap.contract.fields`. Nothing else changes.
  - Docs first, if yes: the Watches in legs d and e that cite `onebigmap.contract.fields`.

## Decisions

Short version:
- D17	Yes: a dossier is one county
- D18	Yes, reject a repeated parcel. No rule for one layer version per dossier
- D19	Option 1: field validators that store nothing
- D20	Tuples now
- D21	File it for Option B
- D22	Yes: the package root is the one door

### D17 and D18: one county, each parcel once

The two-county test that F10 added predates D2, the decision that a region is one county. A dossier carries one region_digest, and every route works in one county. If Option C ever needs dossiers that span counties, loosening this rule is safe: every dossier stored before then still validates. Tightening it later would break stored data, so tighten now.

On D18, I agree with leaving out the one-version-per-layer rule. The cache key includes layer_version, so the assembler can't mix versions, and each answer already states its own.

- [ ] Spec, Dossier section, new bullet: "Every parcel in a dossier is in one county, and appears once in `parcels`."
- [ ] Model: reject a dossier whose parcels span counties
- [ ] Model: reject a repeated parcel id (dossier.py:109 already builds the set; compare its size with the list's)
- [ ] Turn test_one_apn_in_two_counties_is_two_parcels into a rejection test
- [ ] Keep test_the_same_apn_in_another_county_is_not_the_parcel as the APN collision test

### D19: option 1

Option 2 writes into a frozen model with object.__setattr__, which goes around the guarantee that frozen exists to give. Option 3 leaves a trap in every future test that compares dossiers. Option 1 also moves the error onto the key that's wrong.

The trap in option 1 is a dossier whose answers fail validation. Pydantic still runs the later field validators, but info.data has no "answers" key. The validator has to skip its check there, not crash on a missing key.

- [ ] Replace _derived_fields_agree with a field_validator on each *_given field: compare the input with the value derived from info.data["answers"], then return None
- [ ] When "answers" is missing from info.data, skip the check; the model already fails on answers
- [ ] Class docstring: answers is declared above the two *_given fields, and four tests pin that order
- [ ] Test: a dossier loaded without the derived keys == the same dossier loaded from its own dump, in JSON mode and Python mode
- [ ] stack: line for stack-notes pydantic.md, first note: field validators that check and return None keep == working after a round trip

### D20: tuples now

There's one builder for a Dossier, it isn't written yet, and no test changes. The two open items, model_copy skipping rules ([h-b5016f]) and detail/caveats changing in place ([t-06dd86]), stay as filed.

- [ ] Type parcels and answers as tuple[..., ...]
- [ ] Watch for [s-2dd81c] leg a (dossier assembly): collect answers in a list, then build the Dossier once with tuple(...). A list is rejected

### D21: file it

Phase 0 always returns aggregate: null, and Option A may change what a row is. Here's the item for techdebt.md. The ID is yours to fill in:

markdown
- [ ] [t-<id>] Hold `aggregate` to its dossier. Today the model checks its shape only, so two 640.48-acre parcels validate with a total of 5.0 acres or `distinct_owners: 99`. When Option B turns aggregates on: each field must equal the value derived from `parcels` and `answers`, comparing the two acre totals with `math.isclose` rather than `==`; both totals get `gt=0` and `Unit.ACRES`, like Parcel's acreages; and the spec's aggregate table gains the sentence `worst_verdict` already has: "if present, they must equal the derived values." It waits because Phase 0 always returns `aggregate: null`, and Option A may change what a row is. Lands with Option B.
      (Found during [s-faab97-a], 2026-10-08.)

### D22: yes, one door

Legs b to e are about to write their first contract imports. Settling the door now costs one edit to parcels/base.py. Settling it later means editing every caller. I'd add one test the review didn't propose: pin __all__ itself. That stops Verdict or format_number from quietly leaving the public list.

- [ ] Docs first: the Watches in legs d and e that cite onebigmap.contract.fields now cite the package root
- [ ] Package docstring: "Code outside onebigmap.contract imports from the package root only. __all__ is the list."
- [ ] Add ContractModel, NAME_PATTERN, VERSION_PATTERN and RANKED_VERDICTS to __all__
- [ ] parcels/base.py: import Parcel from onebigmap.contract
- [ ] Test: walk every module outside the contract package and its tests with ast; every onebigmap.contract import comes from the root
- [ ] Test: pin __all__ as a set, and check each name in it imports. A name leaves only o

## Agent Checklist

TURN 1: docs updates, including housekeeping and techdebt items (Ref: ADR-001)
TURN 2: quick fixes
TURN 3+: more difficult fixes, blocked into reasonable turns for attention

Not compiled yet. The turns, the text to paste and each item's "expect" are written once
D17–D22 are answered. The items below wait on no decision. Their IDs are reserved now so
the `e-` file can point at them. Item letters: **P** is text to paste into a doc, **C** is
a check that changes nothing, **F** is a fix to source or tests.

- [ ] **F31.** (tick a follow-up) Give `src/onebigmap/contract/dossier.py` a module
      docstring that orients a reader, as `fields.py:1-12` does: what the file builds, in
      what order, and why two fields exist only for input. Say in `worst_of` and
      `count_verdicts` that each reads its iterable once (N5, E4).
- [ ] **F32.** (check before [s-2dd81c] leg a) Add the tests the mutation runs found
      missing, in `tests/contract/test_dossier.py` (E18, E3):
  - each of the seven input keys is required: a record without it is rejected at that
    key, with type `missing` (M4, M5, M6)
  - an off-grammar `threshold_set` on the dossier is rejected at `threshold_set` (M3)
  - a dossier with no answers validates, with a null `worst_verdict` and eight zeros (M2)
- [ ] **F33.** (check before [s-2dd81c] leg a) Test the Python path in
      `tests/contract/test_dossier.py`: a Dossier built from Python objects derives the
      same two fields, and one given a `worst_verdict=` that disagrees is rejected (E23).
- [ ] **F34.** (tick a follow-up) Assert in `tests/contract/test_dossier.py` that a
      Dossier rejects an unknown top-level key, and that assigning to a built Dossier
      raises `frozen_instance` (E24).
- [ ] **F35.** (tick a follow-up) In `tests/contract/test_loading.py`, make
      `test_parsed_json_fails_model_validate` assert on error types, so each of the four
      kinds the package docstring names is pinned: a date, a datetime and a tuple for
      Parcel, an enum and a datetime for LayerAnswer (E28).
- [ ] **F36.** (tick a follow-up) Name the parcel in the two fit errors at
      `dossier.py:113` and `:116`, keeping the phrases the tests match on (N4).
- [ ] **F37.** (check before [s-8fc4a3] leg a) Give the computed `worst_verdict` a return
      type that names the three ranked verdicts, so the serialization schema says `fail`,
      `flag`, `pass` or null, as the spec does. Add a test that reads the schema (N6).
- [ ] **F38.** (already tracked: [s-faab97] leg a Follow-up, last line) Do that line's
      `test_dossier.py` half here: give the file `rejects_at`, make `match` required in
      `rejects`, and replace the three calls with no match and the four that match a bare
      field name (E19). `test_parcel.py`'s 15 calls stay on the open line.
- [ ] **C13.** (tick a follow-up) After the fixes, plant M2 to M6 again, one at a time, in
      a scratch copy. The review agent runs this one, not the coding agent.
  - expect: each fails at least one test.
- [ ] **C14.** (tick a follow-up) Run
      `uv run pytest tests/contract/test_dossier.py --cov=onebigmap.contract.dossier --cov-branch --cov-report=term-missing`.
  - expect: 100%, with nothing under Missing and 0 under BrPart. Today: 58 statements, 18
    branches.
- [ ] **P12.** (tick a follow-up) Add a `stack: pydantic` line to
      `docs/sprints/housekeeping.md`: on a model that forbids extra keys, JSON input
      accepts a key equal to an aliased field's Python name and drops its value, while
      Python input rejects it (N3).
- [ ] **P13.** (tick a follow-up) Add a `kit:` line to `docs/sprints/housekeeping.md` for
      the template fixes in the `e-` file's process notes K1 to K5.
- [ ] **P14.** (tick a follow-up) Add a `kit:` line to `docs/sprints/housekeeping.md`:
      guidance on writing a module docstring, taken from `fields.py` and from F31 once it
      lands (N5).
- [ ] **P15.** (tick a follow-up) In `docs/sprints/plan.md`, change the [s-faab97] row's
      status from `planned` to `in progress`, as the sprint file says (N7).

### Already tracked, and handled by design

- already tracked: [s-faab97] leg a Follow-up, last line. `rejects_at` and a required
  `match` for `test_parcel.py` and `test_dossier.py` (E19). F38 takes this file's half.
- already tracked: [h-648b9a]. `match` on a short word passes for any Pydantic error.
- already tracked: [t-06dd86] and [h-b5016f]. Frozen stops assignment only, and
  `model_copy(update=...)` skips validation. D20 decides whether the Dossier's lists join
  them.
- already tracked: [s-faab97] leg a Done-when, first box. The clean clone. Its note counts
  214 tests, and the suite now has 469.
- already tracked: [h-26a1ca]. Three of the process notes (K6 in the `e-` file).
- handled by design; verify: `worst_verdict` reads `pass` beside `unknown` or
  `unavailable` answers (E2).
  - look: `docs/design.md` → Why there is no single overall verdict
  - expect: "An unanswered question is not a better or worse answer. It is a different
    kind of row."
- handled by design; verify: the model doesn't check that every layer answers (E3).
  - look: `docs/interface-spec.md` → The Dossier object, first bullet under the table
  - expect: "that every registered layer answers is the assembler's rule".
- handled by design; verify: the loading rule has no per-model test (E29).
  - look: the Watch lists in `docs/sprints/remaining/sprint-8df673-parcel-source.md` and
    `docs/sprints/remaining/sprint-2dd81c-dossier-cache.md`
  - expect: a leg b Watch in each that says to load through `model_validate_json`.
- handled by design; verify: two cross-field errors report as one.
  - look: `src/onebigmap/contract/dossier.py:95-124`
  - expect: two `after` validators. When the first raises, the second doesn't run
    (tested).
- not re-raised: `RANKED_VERDICTS` and `RULE_VERDICTS` are two definitions that a test
  holds equal. F22 of the previous review chose that.

Sources:

- https://pydantic.dev/docs/validation/latest/concepts/alias/ — `validate_by_alias` is on and `validate_by_name` is off by default; the page says nothing about extra keys (N3, P12)
- https://pydantic.dev/docs/validation/latest/concepts/fields/ — `computed_field` is included when serializing and in the serialization schema, and Pydantic adds no validation to it; `exclude` keeps a field out of dumps (E6, N6, F37)
- https://pydantic.dev/docs/validation/latest/concepts/validators/ — a field validator reads already validated fields from `info.data`, in definition order; an `after` model validator runs once the whole model is valid (D19)
- https://pydantic.dev/docs/validation/latest/concepts/models/ — a frozen model's mutable contents can still change; `model_copy` updates aren't validated; `model_fields_set` (E10, D19, D20)
