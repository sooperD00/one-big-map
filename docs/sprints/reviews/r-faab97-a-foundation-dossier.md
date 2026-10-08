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
- This file holds two things: the decisions, and the coding agent's checklist. All six
  decisions were answered on 2026-10-08, and the checklist was compiled from them.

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

D17 to D22 were decided on 2026-10-08. D23 was added the same day, after TURN 2, from a
note the coding agent left under F35, and was answered that day too. Nothing here is
still open. The Decisions section below holds the answers as they were given. The Agent Checklist carries each one in full,
as text to paste and fixes to make, so the coding agent works from the checklist and reads
these two sections for the reasons.

- [x] **D17.** Decide: does a dossier hold parcels from one county only? My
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
  - Decision: yes. One spec bullet covers D17 and D18: "Every parcel in a dossier is in
    one county, and appears once in `parcels`." Loosening the rule later is safe, and
    tightening it later would reject saved dossiers, so it goes in now.
  - Docs first: P16 (the spec bullet), P17 (the reason, in design.md). Code: TURN 3, F39.

- [x] **D18.** Decide: does the model reject the same parcel twice in `parcels`? My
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
  - Decision: yes for a repeated parcel. No rule holds a layer to one `layer_version` per
    dossier.
  - Docs first: P16, the same spec bullet as D17. Code: TURN 3, F39.

- [x] **D19.** Decide: should a dossier compare equal to itself after a round trip? My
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
  - Decision: option 1, field validators that store nothing. When `answers` failed
    validation it is missing from `info.data`, and each validator skips its check.
  - Docs first: none in the spec. P12 holds the `stack:` line. Code: TURN 4, F40.

- [x] **D20.** Decide: type `parcels` and `answers` as tuples now, or add them to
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
  - Decision: tuples now. [h-b5016f] and [t-06dd86] stay as filed.
  - Docs first: none in the spec, where "list of Parcel" is still a JSON array. P19 is
    the Watch for [s-2dd81c] leg a. Code: TURN 5, F41.

- [x] **D21.** Decide: hold `aggregate` to its dossier now, or file it for Option B? My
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
  - Decision: file it for Option B, as [t-056c84].
  - Docs: P20, the tech-debt item. No code.

- [x] **D22.** Decide: is the root of `onebigmap.contract` the one door for code outside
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
  - Decision: yes, one door. One test more than proposed: pin `__all__` itself, so a name
    leaves the public list only on purpose.
  - Docs first: P18, three lines in the sprint file that cite a submodule. Code: TURN 6,
    F42.

- [x] **D23.** Decide: should a record refuse a `parcel_id` written as a JSON object? My
      recommendation: no, leave it and say what is true in the docstring, because nothing
      in the pipeline writes that form, the two strings inside are still checked, and
      refusing it takes a `before` validator on a field that isn't a string.
  - Status: check before TURN 5, where the fix would land if the answer is yes. Nothing
    waits on it otherwise. F42's docstring sentence is the same either way.
  - Evidence: N8. The spec gives one shape, `[county_fips, apn_normalized]`. A LayerAnswer
    also loads `{"county_fips": "04013", "apn_normalized": "50385011"}`, in JSON mode and
    in Python mode, and dumps it as the array (tested). The JSON Schema says array only.
  - Why it happens: `ParcelId` is a NamedTuple. Pydantic builds one from its arguments,
    by position or by name, and strict mode doesn't change that. A plain `tuple[...]`
    field beside it rejects a list in Python mode.
  - What stays strict: a number for either string is rejected, a third item is rejected,
    and both patterns hold (tested).
  - If yes: `LayerAnswer.parcel_id` gets a field-level `BeforeValidator` that raises on a
    dict. Tested on a scratch copy: all 483 pass, the object form is rejected at
    `parcel_id`, and both round trips stay equal. It leans on the leniency it narrows:
    after a `before` validator the field validates as Python input, and that works only
    because a NamedTuple takes a list there. One more small fix in TURN 5, in `answer.py`,
    with one test.
  - If no: nothing changes but the docstring (F42) and the `stack:` line (P23).
  - Decision: no. Nothing outside the service writes these records in, the object form
    never survives a round trip, and the JSON Schema already says array only. What would
    change the answer: anything outside the service starting to write LayerAnswer or
    Dossier JSON in. The docstring carries that.
  - Docs: none in the spec. Code: TURN 6, F42's docstring. P23 filed the `stack:` line in
    TURN 3. No change to `answer.py`, and no new test.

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

- [c] Spec, Dossier section, new bullet: "Every parcel in a dossier is in one county, and appears once in `parcels`." → P16
- [c] Model: reject a dossier whose parcels span counties → F39
- [c] Model: reject a repeated parcel id (dossier.py:109 already builds the set; compare its size with the list's) → F39
- [c] Turn test_one_apn_in_two_counties_is_two_parcels into a rejection test → F39
- [c] Keep test_the_same_apn_in_another_county_is_not_the_parcel as the APN collision test → F39

### D19: option 1

Option 2 writes into a frozen model with object.__setattr__, which goes around the guarantee that frozen exists to give. Option 3 leaves a trap in every future test that compares dossiers. Option 1 also moves the error onto the key that's wrong.

The trap in option 1 is a dossier whose answers fail validation. Pydantic still runs the later field validators, but info.data has no "answers" key. The validator has to skip its check there, not crash on a missing key.

- [c] Replace _derived_fields_agree with a field_validator on each *_given field: compare the input with the value derived from info.data["answers"], then return None → F40
- [c] When "answers" is missing from info.data, skip the check; the model already fails on answers → F40
- [c] Class docstring: answers is declared above the two *_given fields, and four tests pin that order → F40 (the docstring names no count: five tests pin the order once F33 lands)
- [c] Test: a dossier loaded without the derived keys == the same dossier loaded from its own dump, in JSON mode and Python mode → F40
- [c] stack: line for stack-notes pydantic.md, first note: field validators that check and return None keep == working after a round trip → P12

### D20: tuples now

There's one builder for a Dossier, it isn't written yet, and no test changes. The two open items, model_copy skipping rules ([h-b5016f]) and detail/caveats changing in place ([t-06dd86]), stay as filed.

- [c] Type parcels and answers as tuple[..., ...] → F41
- [c] Watch for [s-2dd81c] leg a (dossier assembly): collect answers in a list, then build the Dossier once with tuple(...). A list is rejected → P19

### D21: file it

Phase 0 always returns aggregate: null, and Option A may change what a row is. Here's the item for techdebt.md. The ID is yours to fill in:

- [c] [t-056c84] Hold `aggregate` to its dossier. Today the model checks its shape only, so two 640.48-acre parcels validate with a total of 5.0 acres or `distinct_owners: 99`. When Option B turns aggregates on: each field must equal the value derived from `parcels` and `answers`, comparing the two acre totals with `math.isclose` rather than `==`; both totals get `gt=0` and `Unit.ACRES`, like Parcel's acreages; and the spec's aggregate table gains the sentence `worst_verdict` already has: "if present, they must equal the derived values." It waits because Phase 0 always returns `aggregate: null`, and Option A may change what a row is. Lands with Option B.
      (Found during [s-faab97-a], 2026-10-08.)

### D22: yes, one door

Legs b to e are about to write their first contract imports. Settling the door now costs one edit to parcels/base.py. Settling it later means editing every caller. I'd add one test the review didn't propose: pin __all__ itself. That stops Verdict or format_number from quietly leaving the public list.

- [c] Docs first: the Watches in legs d and e that cite onebigmap.contract.fields now cite the package root → P18
- [c] Package docstring: "Code outside onebigmap.contract imports from the package root only. __all__ is the list." → F42
- [c] Add ContractModel, NAME_PATTERN, VERSION_PATTERN and RANKED_VERDICTS to __all__ → F42
- [c] parcels/base.py: import Parcel from onebigmap.contract → F42
- [c] Test: walk every module outside the contract package and its tests with ast; every onebigmap.contract import comes from the root → F42
- [c] Test: pin __all__ as a set, and check each name in it imports. A name leaves only on purpose → F42

### D23: No. Take the agent's recommendation.

The leniency only matters if something sends the service a record it didn't write itself, and nothing does. Cache rows, fixtures and response read-backs are all produced by the service in array form. A record in object form also never survives a round trip: it always dumps as the array, so the leniency can't spread. The JSON Schema already tells outside readers "array only". Against that, the fix is a before validator that only works because of the same leniency it narrows. That's clever code with nothing to protect.

What would change my answer: anything outside the service starting to write these records in. For example, Option F posting dossiers back from a GIS portal. Put that trigger in the docstring so the decision carries its own expiry.

- [c] F42 docstring: say what is true — parcel_id also loads from {"county_fips", "apn_normalized"}, because ParcelId is a NamedTuple, and always dumps as the array the spec and JSON Schema give. Revisit if anything outside this service starts writing LayerAnswer or Dossier JSON in → F42 (its second block; the trigger is written as a fact, so the comment stays true in the present tense)
- [c] P23: add the stack: line about NamedTuple fields accepting objects under strict mode → P23 (done in TURN 3, as [h-2f6867])
- [x] No change to answer.py, and no new test → nothing to do. F42 says so

## Agent Checklist

Compiled 2026-10-08 from D17–D22 and the `e-` file's findings. Every "expect" below was
measured that day by applying the whole change set to a scratch copy, turn by turn. None
of it is in the repo.

Rules for the agent:

1. Work the turns in order. Stop after each one and report what changed, the last line of
   `uv run pytest -q`, and any item whose "expect" didn't hold.
2. TURN 1 is docs only. No source or test file changes before it is done.
3. If an "expect" doesn't hold, stop and say so. Don't bend code or a test to fit it.
4. Item letters: **P** is text to paste into a doc, **C** is a check that changes
   nothing, **F** is a fix to source or tests.
5. Searches run from any folder in the repo. This Mac's `git grep -E` has no `\b`.
6. `housekeeping.md` and `techdebt.md` may hold uncommitted edits. Append to them. Don't
   reorder or reformat what is there.
7. Every decision is closed. If an item reads as a choice, stop and ask. Don't choose.
8. Line numbers are as the files stood at `0fdcb50`, before any edit here. They drift as
   you go, so find the place by the name or text beside the number.
9. "Rejected at" a field means every error raised has that field first in its `loc`. F38
   adds the helper that checks it, `rejects_at`, and later items use it.
10. Suite counts assume the tests are written as listed: one function per name, and one
    case per listed value. Split a test another way and your count differs. What must
    hold is no failures, and the named tests.

Nothing here blocks the demo. Each status says what the item must land before.

| Turn | Holds | Suite at the end |
|---|---|---|
| 1 | docs | 469 passed. No test reads what changes |
| 2 | test gaps, tests only | 483 passed |
| 3 | D17, D18: one county, each parcel once | 484 passed |
| 4 | D19: the two input checks become field validators | 486 passed |
| 5 | D20: tuples. F36 and F37 | 489 passed |
| 6 | D22: one door | 490 passed |
| 7 | F43 and F44, then closing checks and ticks | 491 passed |

Added on 2026-10-08, after TURN 2: P22 and P23 at the head of TURN 3, P24 at the head of
TURN 4, and one more paragraph in F42's docstring. All four are docs or a docstring, so no
count above changes. D23 was answered no, so no turn gains a fix or a test from it.

Added on 2026-10-08, after TURN 6: F43 and F44 at the head of TURN 7, from two notes the
coding agent left under F42 and F37. F44 adds one test, so TURN 7 ends at 491. C14's
statement count is corrected from 73 to 74.

Marked on 2026-10-08, after TURN 3, at the maintainer's word: the boxes inside each paste
block that has been pasted now read `[c]`, captured. Each was pasted with an open box,
and the copy in its target file keeps its own mark. So a search of this file for an open
box finds only work that is still open. P21's block kept its open box until TURN 7
pasted it.

### TURN 1: docs

- [x] **P16.** (check before [s-2dd81c] leg a) In `docs/interface-spec.md`, under
      "## The Dossier object", add the P16 line as the first bullet under the field table,
      above the bullet that starts "`answers` holds one answer per layer per parcel."
      (D17, D18)
  - expect: that list has seven bullets. No test reads it.
  - result: held. Seven bullets, and this one is first.

P16 block:

```markdown
- Every parcel in a dossier is in one county, and appears once in `parcels`.
```

- [x] **P17.** (check before [s-2dd81c] leg a) In `docs/design.md`, under
      "## Why a region file", add the P17 paragraph after the paragraph that starts
      "A region is one county." (D17)
  - Why: the spec's header sends every because-sentence to design.md. The decision named
    only the spec bullet. This paragraph is its reason, in the decision's own words, and
    was added when this checklist was compiled.
  - result: pasted where the item says. One thing to look at: the paragraph after it
    opens "That box", and the box it means is in the section's first paragraph. That was
    one paragraph up, and is now two. Nothing was reworded.
  - answer (review agent, 2026-10-08): a fair catch. P22, the first item of TURN 3, moves
    the paragraph into a section of its own, so "That box" is one paragraph from its box
    again.

P17 block:

```markdown
A dossier is one county too. It names one region file by its digest, and every route works in one county. The rule can be loosened later without harm, because every dossier saved before then would still validate. Tightening it later would reject saved dossiers, so it is tight from the start.
```

- [x] **P18.** (check before leg b) Edit
      `docs/sprints/remaining/sprint-faab97-foundation.md` in four places. (D22, and the
      leg's record)
  - Leg a: paste the P18 Follow-up block after the 2026-10-06 Follow-up list (`:81-88`).
  - Leg a, Decisions (`:51`): replace "The formatter is
    `onebigmap.contract.formats.format_number`." with "The formatter is `format_number`,
    defined in `contract/formats.py`."
  - Leg d, Watch (`:177`): replace "`NAME_PATTERN` in `onebigmap.contract.fields`" with
    "`NAME_PATTERN` in `onebigmap.contract`".
  - Leg e, Watch (`:221`): replace "`VERSION_PATTERN` in `onebigmap.contract.fields`" with
    "`VERSION_PATTERN` in `onebigmap.contract`".
  - The decision named the two Watches. The Decisions line at `:51` is a third place
    that sends a reader through a submodule, found by the search below.
  - run: `git grep --untracked -nE 'onebigmap\.contract\.(answer|dossier|enums|fields|formats|geojson|parcel)' -- ':/docs/sprints/remaining'`
    - expect: no hits. Before the edits it finds three lines: `:51`, `:177` and `:221`.
    - result: held. Three lines before, at `:51`, `:177` and `:221`, and no hits after.

P18 Follow-up block:

```markdown
**Follow-up** (2026-10-08, from the dossier review; D17 and D18 are in the spec)
- [c] D17: Reject a dossier whose parcels sit in more than one county.
- [c] D18: Reject a parcel that appears twice in `parcels`. No rule holds a layer to one `layer_version` per dossier.
- [c] D19: Check `worst_verdict` and `verdict_counts` on input in two field validators that store nothing, so a dossier loaded from its own dump equals the original. Test that in JSON mode and in Python mode.
- [c] D20: Type `parcels` and `answers` as tuples.
- [c] D21: Filed as [t-056c84]. No code.
- [c] D22: Code outside `onebigmap.contract` imports from the package root only. Add `ContractModel`, `NAME_PATTERN`, `VERSION_PATTERN` and `RANKED_VERDICTS` to `__all__`, import `Parcel` from the root in `parcels/base.py`, and pin both with tests.
- [c] Close the test gaps the review's mutation runs found, name the parcel in the two fit errors, and narrow the output schema of `worst_verdict`: F32 to F38 in `docs/sprints/reviews/r-faab97-a-foundation-dossier.md`.
```

- [x] **P19.** (carry forward to [s-2dd81c]) Add the P19 bullet to the end of the Watch
      list in `docs/sprints/remaining/sprint-2dd81c-dossier-cache.md`. (D20, D17, D18)
  - result: pasted as the list's sixth bullet, which is the last line of the file.

P19 block:

```markdown
- (leg a) The Dossier holds `parcels` and `answers` as tuples (D20). Collect answers in a list while the layers run, then build the Dossier once, with `tuple(...)`. A list is rejected, and nothing can be appended to a built Dossier. The Dossier also rejects parcels from two counties, and a parcel that appears twice (D17, D18).
```

- [x] **P20.** (tech debt) Append the P20 item to `docs/sprints/techdebt.md`. (D21)
  - The ID is new. Nothing else in the repo used it when this checklist was compiled.
  - result: appended. Before the paste, `git grep --untracked 056c84` found the ID in
    this file only.

P20 block:

```markdown
- [c] [t-056c84] Hold `aggregate` to its dossier. Today the model checks its shape only, so two 640.48-acre parcels validate with a total of 5.0 acres or `distinct_owners: 99`. When Option B turns aggregates on: each field must equal the value derived from `parcels` and `answers`, comparing the two acre totals with `math.isclose` rather than `==`; both totals get `gt=0` and `Unit.ACRES`, like Parcel's acreages; and the spec's aggregate table gains the sentence `worst_verdict` already has: "if present, they must equal the derived values." It waits because Phase 0 always returns `aggregate: null`, and Option A may change what a row is. Lands with Option B.
      (Found during [s-faab97-a], 2026-10-08.)
```

- [x] **P12.** (tick a follow-up) Append the two P12 items to
      `docs/sprints/housekeeping.md`. Both are `stack:` lines, written for a public repo.
      (N3, D19)
  - Both IDs are new, checked the same way.
  - result: appended. Before the paste, both IDs were in this file only.

P12 block:

```markdown
- [c] [h-2f1b08] stack: pydantic — on a model with `extra="forbid"`, JSON input accepts a key equal to an aliased field's Python name, and drops its value. Given `b_given: int | None = Field(default=None, alias="b")`, `model_validate_json('{"a": 1, "b_given": 5}')` returns `b_given=None` with no error, whatever the value holds. `model_validate` and `model_validate_strings` reject the same key as `extra_forbidden`. With a required aliased field, the only error is the alias reported missing. With `validate_by_name=True` the name is a real input, and when both spellings are present the alias wins and the other value is dropped. So a closed model is not closed to those key names in JSON mode. Don't count on `extra="forbid"` to catch them, and test an input-only alias field with JSON text as well as Python input. Verified on Pydantic 2.13.5 and pydantic-core 2.46.5. The alias docs don't describe it.
      (Found in the dossier.py review, 2026-10-08.)
- [c] [h-8ac654] stack: pydantic — the note "A model-level `before` or `wrap` validator turns strict JSON input into Python input" says to compare an input-only field in an `after` validator, with `model_fields_set`. That leaves what the input said stored on the model, so a model loaded with the key is not `==` to the same model loaded without it, though both dump the same JSON. Give the input-only field a `field_validator` instead: compare the input with the value derived from `info.data`, and return None. Nothing is stored, `==` holds after a round trip, the error lands on the key that is wrong, and `model_fields_set` isn't needed, because a field validator doesn't run for an omitted key. Two cautions. `info.data` holds only the fields declared above this one, so declare the source field first and keep a test that fails when the order changes. And a source field that failed validation is missing from `info.data`, so skip the check there. Verified on Pydantic 2.13.5.
      (Found in the dossier.py review, 2026-10-08.)
```

- [x] **P13.** (tick a follow-up) Append the P13 item to `docs/sprints/housekeeping.md`.
      It is a `kit:` item for the process notes K1 to K5 in the `e-` file.
  - result: appended. Before the paste, the ID was in this file only.

P13 block:

```markdown
- [c] [h-5a79e2] kit: five fixes to the review templates, found while running the review prompt on four files.
      (Raised in the dossier.py review, 2026-10-08.)
      - [c] `e-template.md`: the sample row has one more cell than its header. It ends `| pending | | | ||`.
      - [c] `e-template.md`: add the three headings its own text and the earlier `e-` files use: Found in the code (N#), Intent pass, and Process notes (K#).
      - [c] Pick one home for Exercises. The `r-` template has the section, and the prompt and the `l-` template put them in the teaching file. That file is outside git, so a tracked `r-` file can't point at it.
      - [c] Give "Lands in" a value for a closed row that is worth teaching, or say that `—` is right and the `l-` file carries it.
      - [c] The template wants `F#`, `C#` and `P#` in "Lands in" at COMPARE, and the prompt compiles the Agent Checklist at step 5. Say that IDs for items waiting on no decision are reserved at step 3.
```

- [x] **P14.** (tick a follow-up) Append the P14 item to `docs/sprints/housekeeping.md`.
      (N5)
  - result: appended. Before the paste, the ID was in this file only.

P14 block:

```markdown
- [c] [h-c0acc2] kit: write down how a module docstring is written, as an ADR or a handbook section. The model is `fields.py` in one-big-map's contract package: what the file builds and why, in the order a reader meets it, with one comparison to something the reader already knows, such as SQL or a spreadsheet. A docstring says what the file does, never what the language does. A one-line docstring that only names the object orients nobody. Check sprinter-kit's drafts folder first, where a draft may already sit.
      (Raised in the dossier.py review, 2026-10-08.)
```

- [x] **P15.** (tick a follow-up) In `docs/sprints/plan.md`, in the Order table, change
      the [s-faab97] row's status from `planned` to `in progress`. (N7)
  - expect: the row agrees with `sprint-faab97-foundation.md:4`.
  - result: held. `plan.md:23` and the sprint file's `:4` both read `in progress`.

- [x] End of TURN 1. Run `uv run pytest -q` → expect `469 passed`.
  - result: held, on 2026-10-08. `469 passed` before the edits and after. A script
    compared the eight paste blocks above with their target files, and each is in place
    line for line. Seven doc files changed, and no source or test file.
  - filed after the turn, at the maintainer's word: two `kit:` items the coding agent
    raised. [h-9e927b] is where a review turn's record goes, and [h-3e44b4] is that a
    review turn has no reading list of its own.

### TURN 2: test gaps, tests only

No source file changes in this turn. Every test here passes on today's code.

- [x] **F38.** (already tracked: [s-faab97] leg a Follow-up, last line) In
      `tests/contract/test_dossier.py`, make `match` required in `rejects` (`:24`), and
      add `rejects_at` under it. Copy both from `tests/contract/test_answer.py:16-27`,
      comments included. Then change eight call sites: (E19)

  | Where | Today | Becomes |
  |---|---|---|
  | `:148`, `:154` | `rejects(dumped, "verdict_counts")` | `rejects(dumped, "verdict_counts must equal")` |
  | `:160` | `rejects(dumped)` | `rejects_at(dumped, "verdict_counts")` |
  | `:168` | `rejects(dossier_json)` | `rejects_at(dossier_json, "parcels")` |
  | `:215` | `rejects(dossier_json, "threshold_set")` | `rejects(dossier_json, "read a different threshold_set")` |
  | `:225` | `rejects(dossier_json, "aggregate")` | `rejects(dossier_json, "aggregate is null for a single parcel")` |
  | `:273` | `rejects(two_parcel_json)` | `rejects_at(two_parcel_json, "aggregate")` |
  | `:291-294` | the inline `loc` assertion | `rejects_at(dossier_json, key)` |

  - `test_parcel.py`'s 15 calls stay on the sprint file's open line. P21 rewords it.
  - expect: no test changes result. A call with no match now fails with `TypeError`.
  - result: held. With the helpers and the eight call sites changed and nothing else,
    the suite stayed at `469 passed`. `diff` finds the two helpers identical to
    `test_answer.py:16-27`. `rejects({})` raises
    `TypeError: rejects() missing 1 required positional argument: 'match'`. C15's first
    search finds no call without a match, where it found 3.

- [x] **F32.** (check before [s-2dd81c] leg a) Add four tests to
      `tests/contract/test_dossier.py`, for the gaps the mutation runs found. (E18, E3)
  - `test_every_stored_key_is_required`, one case for each of `parcels`, `answers`,
    `threshold_set`, `threshold_digest`, `region_digest`, `aggregate` and `assembled_at`.
    Delete the key from `dossier_json`. The errors are exactly one: `loc` `(key,)`, type
    `missing`. (M4, M5, M6)
  - `test_the_dossiers_own_threshold_set_follows_the_grammar`. Keep only the two stub
    answers, `dossier_json["answers"][2:]`, so no answer's `threshold_set` can disagree
    first. Set the dossier's to `"Solar Utility"`. Rejected at `threshold_set`. (M3)
  - `test_no_answers_gives_a_null_worst_verdict_and_eight_zeros`. Set `answers` to `[]`.
    It loads, `worst_verdict` is None, and the eight counts are all 0. (M2)
  - `test_the_summaries_pool_every_parcel`. Add a second parcel, APN `50385012`, and one
    answer for it: `answer_json` with that `parcel_id` and `"verdict": "fail"`.
    `worst_verdict` is `fail`, the `fail` count is 1, and the counts sum to 5. (M13)
  - result: added, and all ten cases pass on today's code. The seven keys are a list at
    the top of the file, `STORED_FIELDS`, which F33 reads too. The two summary tests sit
    under "Derived fields", the grammar test after `test_assembled_at_must_be_utc`, and
    the required-key test in a new last section, "The record as a whole".

- [x] **F33.** (check before [s-2dd81c] leg a) Add two tests to
      `tests/contract/test_dossier.py`, for the Python path the assembler will use. (E23)
  - Both build from a loaded dossier's seven stored fields, read with `getattr`, so they
    hold after TURN 5 turns the two lists into tuples.
  - `test_a_dossier_built_from_python_objects_derives_the_same`. `Dossier(**fields)` has
    `worst_verdict` `flag`, and the same `verdict_counts` as the loaded one.
  - `test_a_worst_verdict_keyword_that_disagrees_is_rejected`.
    `Dossier(**fields, worst_verdict=Verdict.PASS)` raises `ValidationError`, matching
    "worst_verdict must equal".
  - result: added, and both pass. A helper, `stored_fields(dossier)`, does the `getattr`
    read over `STORED_FIELDS`, so F41's list test can build from it too.

- [x] **F34.** (tick a follow-up) Add two tests to `tests/contract/test_dossier.py`. (E24)
  - `test_unknown_keys_are_rejected`. Add `"acres": 640.48` to `dossier_json`. Rejected
    at `acres`.
  - `test_the_model_is_frozen`, with the docstring `test_parcel.py:347` has. Assigning
    `dossier.aggregate = None` raises `ValidationError`, matching "frozen".
  - result: added, and both pass. They are in "The record as a whole".

- [x] **F35.** (tick a follow-up) In `tests/contract/test_loading.py`, make
      `test_parsed_json_fails_model_validate` (`:17`) compare error types in place of
      its two `match` strings. (E28)
  - `Parcel.model_validate(parcel_json)` raises exactly these types: `date_type`,
    `datetime_type`, `tuple_type`.
  - `LayerAnswer.model_validate(answer_json)` raises exactly these: `is_instance_of`,
    `datetime_type`.
  - Why: `match="valid date"` also matches "valid datetime", so the date was never
    pinned apart from the datetime, and no tuple was asserted. The package docstring
    names all four kinds.
  - result: held, comparing each set of types. The Parcel raises `date_type` at
    `last_sale_date`, `datetime_type` at `source_fetched_at`, and `tuple_type` five times
    at `geometry`. The answer raises `datetime_type` at `fetched_at`, and `is_instance_of`
    at `statistic`, `units` and `verdict`.
  - seen on the way, for the review agent: the answer's `parcel_id` raises nothing. In
    Python mode a two-item list validates and becomes a `ParcelId` (tested). So the
    docstring's "the arrays it uses for tuples" is true of coordinates and not of
    `parcel_id`. Nothing was changed for it.
  - answer (review agent, 2026-10-08): confirmed, and it goes further (tested; N8 in the
    `e-` file). A NamedTuple field isn't held to strict mode for its container. In Python
    mode `parcel_id` loads from a list, a tuple or a dict. In JSON mode it loads from an
    array, or from an object of its two field names. Its two strings stay strict every
    time. The wording does change: F42 now carries the sentence. P23 files the `stack:`
    line. Whether the record should refuse the object form is D23, which is open. This
    test already pins the exception: the answer's set of error types has no `tuple_type`.
  - D23 was answered no later that day. Nothing changes for it but F42's docstring.

- [x] End of TURN 2. Run `uv run pytest -q` → expect `483 passed`: 14 new tests.
  - result: held, on 2026-10-08. `483 passed`. All 14 new tests are in
    `test_dossier.py`, which now holds 59. Two test files changed, and no source file.

### TURN 3: D17 and D18, one county and each parcel once

P22 and P23 were added on 2026-10-08, after TURN 2. Both are docs. Do them before F39.

- [x] **P22.** (check before [s-2dd81c] leg a) In `docs/design.md`, give D17's reason a
      section of its own. (D17; answers the note under P17)
  - Cut the paragraph that starts "A dossier is one county too." from
    "## Why a region file".
  - Paste the P22 block as a new section after that section's last paragraph, which
    starts "County two is a new region file", and above
    "## Why the licensed stub is a national feed".
  - expect: "Why a region file" has its four paragraphs again, as it had before TURN 1.
    `git diff 0fdcb50 -- docs/design.md` shows the new section and nothing else.
  - result: held. That diff is four added lines: the heading, the paragraph, and a blank
    line after each. "Why a region file" has four paragraphs.

P22 block:

```markdown
## Why a dossier is one county

A dossier names one region file by its digest, and a region is one county, so every parcel in a dossier is in that county. Every route works in one county too. The rule can be loosened later without harm, because every dossier saved before then would still validate. Tightening it later would reject saved dossiers, so it is tight from the start.
```

- [x] **P23.** (tick a follow-up) Edit `docs/sprints/housekeeping.md` in two places. (N8,
      and the kit item P13 filed)
  - Append the P23 item. It is a `stack:` line, written for a public repo. Its ID is new.
  - In [h-5a79e2], tick the third sub-bullet, which starts "Pick one home for
    Exercises", and add this sentence to its end: "Done in the kit on 2026-10-08: the
    section moved from the `r-` template to the `l-` template." The maintainer made that
    change.
  - result: done in both places. The item is the last in the file. Before the paste, the
    ID was in this file only.

P23 block:

```markdown
- [c] [h-2f6867] stack: pydantic — a `NamedTuple` field isn't held to strict mode for its container. On a strict model, Python input may give it a list, a plain tuple or a dict of its field names, and JSON input may give it an array or an object. Each becomes the NamedTuple with no error, while a plain `tuple[...]` field beside it rejects a list in Python mode (`tuple_type`). The items inside stay strict: a number for a `str` item is rejected, and so is an extra item. The JSON Schema says array only. So a record with such a field accepts an object its schema doesn't describe, and a rule of thumb like "strict Python input rejects the arrays JSON uses for tuples" is false for it. To refuse the object form, add a field-level `BeforeValidator` that raises on a dict. That works because the NamedTuple still takes a list afterwards. Verified on Pydantic 2.13.5. The docs' conversion table didn't render when checked, so no source yet.
      (Found in the dossier.py review, 2026-10-08.)
```

- [x] **F39.** (check before [s-2dd81c] leg a) In `src/onebigmap/contract/dossier.py`,
      add the `after` validator in the F39 block, above `_answers_fit_the_dossier`
      (`:107`). (D17, D18)
  - The two messages are the two halves of the spec bullet. The repeat check comes
    first, so one parcel listed twice is reported as a repeat.
  - expect on the way, with the validator in and no test edited: `1 failed, 482 passed`.
    The one is `test_one_apn_in_two_counties_is_two_parcels`.
  - Then in `tests/contract/test_dossier.py`:
    - Replace `test_one_apn_in_two_counties_is_two_parcels` (`:197`) with
      `test_parcels_in_two_counties_are_rejected`:
      `rejects(two_county_json, "in one county, not 04013 and 04021")`. Keep the
      `two_county_json` fixture. Its two parcels share an APN, so a match on the county
      message also shows the model saw two parcels, not one parcel twice.
    - Add `test_the_same_parcel_twice_is_rejected`: append `dict(parcel_json)` to
      `dossier_json["parcels"]`, then
      `rejects(dossier_json, "every parcel appears once in parcels")`.
    - Leave `test_the_same_apn_in_another_county_is_not_the_parcel` (`:207`) alone. It is
      the APN collision test now.
  - result: held. With the validator in and no test edited: `1 failed, 482 passed`. The
    one was `test_one_apn_in_two_counties_is_two_parcels`, rejected with "every parcel in
    a dossier is in one county, not 04013 and 04021". After the two test edits:
    `484 passed`. The block is in `dossier.py` line for line. A dossier that breaks both
    rules, one parcel twice and a third in another county, is reported as a repeat
    (tested).

F39 block:

```python
    @model_validator(mode="after")
    def _parcels_are_distinct_and_in_one_county(self) -> Self:
        if len({parcel.parcel_id for parcel in self.parcels}) != len(self.parcels):
            raise ValueError("every parcel appears once in parcels")
        counties = sorted({parcel.county_fips for parcel in self.parcels})
        if len(counties) > 1:
            found = " and ".join(counties)
            raise ValueError(f"every parcel in a dossier is in one county, not {found}")
        return self
```

- [x] End of TURN 3. Run `uv run pytest -q` → expect `484 passed`.
  - result: held, on 2026-10-08. `484 passed`. `test_dossier.py` holds 60 tests. The
    files changed are `dossier.py`, `test_dossier.py`, `design.md` and `housekeeping.md`.
  - fixed after the turn, at the maintainer's word: `dossier.py` ended with a blank line
    after its last `return self`, as it had since before the review. It now ends with
    one newline. No other tracked `.py` file had one. The suite is still `484 passed`.

### TURN 4: D19, the two input checks become field validators

P24 was added on 2026-10-08, after TURN 2, from the coding agent's note under F40. It is
docs. Do it before F40.

- [x] **P24.** (check before [s-2dd81c] leg a) In
      `docs/sprints/remaining/sprint-faab97-foundation.md`, replace the Decisions line on
      the derived fields (`:61`), which starts "`verdict_counts` and `worst_verdict` are
      computed fields.", with the P24 line. (D19)
  - Why: the line says the two input-only fields "carry what the input said to an
    `after` validator". After F40 they carry nothing.
  - run: ``git grep --untracked -n 'after` validator' -- ':/docs/sprints/remaining'``
    - expect: no hits. Before the edit it finds one line, `:61`.
    - result: held. One line before, at `:61`, and no hits after. The line now equals
      the block, and no other line in the sprint file changed.

P24 block:

```markdown
- `verdict_counts` and `worst_verdict` are computed fields. On input they may be omitted, and if present must equal the derived values. Two input-only fields (`alias`, `exclude=True`) receive those two keys, and a field validator on each compares the input with the derived value and stores None (D19). A wrap validator can't do the job, because on a strict model it makes JSON input validate as Python (stack-notes, pydantic.md).
```

- [x] **F40.** (check before [s-2dd81c] leg a) In `src/onebigmap/contract/dossier.py`,
      replace `_derived_fields_agree` (`:95-105`) with the two field validators in the
      first F40 block. (D19)
  - Add `ValidationInfo` and `field_validator` to the `pydantic` import (`:6-12`).
  - `info.data.get("answers")` is the guard the decision asks for. When `answers` failed
    validation it is missing from `info.data`, and the check stands aside.
  - Each validator returns None, so the two `*_given` fields always hold None.
  - Replace the second paragraph of the `Dossier` docstring (`:64-68`) with the second
    F40 block.
  - expect on the way, with the source changed and no test edited: `484 passed`.
  - Then in `tests/contract/test_dossier.py`:
    - `test_a_worst_verdict_that_disagrees_is_rejected` (`:129`) gains a second line:
      `rejects_at(dossier_json, "worst_verdict")`.
    - `test_verdict_counts_that_disagree_are_rejected` (`:145`) gains a second line:
      `rejects_at(dumped, "verdict_counts")`.
    - Add `test_a_dumped_dossier_loads_back_equal`. Load `dossier_json`. Then
      `Dossier.model_validate_json(dossier.model_dump_json()) == dossier`, and
      `Dossier.model_validate(dossier.model_dump()) == dossier`.
    - Add `test_a_broken_answer_is_the_only_error_reported`. Set
      `dossier_json["answers"][0]["verdict"]` to `"nope"`, `worst_verdict` to `"flag"`
      and `verdict_counts` to `{}`. Rejected at `answers`. This runs the guard in both
      validators.
  - Tested: with `answers` declared below the two `*_given` fields, five tests fail on
    the finished suite. The decision counted four, on today's suite, and F33 adds the
    fifth. So the docstring names no number.
  - [c] → P24. From the coding agent, at TURN 1: settle this before TURN 4 starts. The sprint
    file's Decisions line on the derived fields (`sprint-faab97-foundation.md:61`) says
    the two input-only fields "carry what the input said to an `after` validator". After
    F40 they carry nothing, and each check is a field validator. No item rewords that
    line: P18 reworded `:51` in the same block and left `:61` alone. Say whether TURN 4
    rewords it. A sentence that would be true after F40: "Two input-only fields (`alias`,
    `exclude=True`) receive those two keys, and a field validator on each compares the
    input with the derived value and stores None (D19); a wrap validator can't do the
    job, because on a strict model it makes JSON input validate as Python (stack-notes,
    pydantic.md)."
    - answer (review agent, 2026-10-08): yes, TURN 4 rewords it, and before the code. The
      checklist missed it. P24, just above F40, carries your sentence, cut in two. A
      search of the docs outside `reviews/` finds no other line that describes the
      `after` validator, apart from the `stack:` item P12 filed.
  - result: held. With the source changed and no test edited: `484 passed`. After the
    four test edits: `486 passed`. Both blocks are in `dossier.py` line for line. C15's
    second search finds nothing in `src`, where it found 2.
  - what the change does, tested: a disagreement is reported at the key that is wrong,
    `("worst_verdict",)` or `("verdict_counts",)`, and an explicit null for either key is
    a disagreement. The two `*_given` fields hold None whether the keys were given or
    not. A dossier and the one loaded from its dump compare equal, though their
    `model_fields_set` differ.
  - the docstring's order claim, tested without writing a file: a copy of `dossier.py`
    held in memory, with `answers` moved below the two `*_given` fields, accepts a
    `worst_verdict` of `pass`, a null `worst_verdict` and an empty `verdict_counts`. So
    the sentence is true of this file. C13 plants the same change against the suite.

F40 block, the two validators:

```python
    @field_validator("worst_verdict_given")
    @classmethod
    def _worst_verdict_agrees(cls, given: Verdict | None, info: ValidationInfo) -> None:
        answers = info.data.get("answers")
        if answers is not None and given != worst_of(
            answer.verdict for answer in answers
        ):
            raise ValueError("worst_verdict must equal the value derived from answers")
        return None

    @field_validator("verdict_counts_given")
    @classmethod
    def _verdict_counts_agree(
        cls, given: dict[Verdict, int] | None, info: ValidationInfo
    ) -> None:
        answers = info.data.get("answers")
        if answers is not None and given != count_verdicts(
            answer.verdict for answer in answers
        ):
            raise ValueError("verdict_counts must equal the value derived from answers")
        return None
```

F40 block, the docstring's second paragraph:

```python
    On input they may be omitted; if present, they must equal the derived values, so a
    dossier dumped to JSON loads back equal. The two `*_given` fields receive those two
    input keys. Each has a field validator that compares the input with the value
    derived from `answers`, then stores None, so nothing the input said is kept or
    serialized. `answers` is declared above them on purpose: a field validator sees
    only the fields declared before it, and the disagreement tests in test_dossier.py
    fail if the order changes. (A model-level wrap or before validator can't do this
    job: on a strict model it makes JSON input validate as Python input, which rejects
    date strings and coordinate arrays.)
```

- [x] End of TURN 4. Run `uv run pytest -q` → expect `486 passed`.
  - result: held, on 2026-10-08. `486 passed`. `test_dossier.py` holds 62 tests. The
    files changed are `dossier.py`, `test_dossier.py` and the sprint file.

### TURN 5: D20 tuples, and two small fixes

- [x] **F41.** (check before [s-2dd81c] leg a) In `src/onebigmap/contract/dossier.py`
      (`:71-72`), type the two fields as tuples: (D20)
      `parcels: Annotated[tuple[Parcel, ...], Field(min_length=1)]` and
      `answers: tuple[LayerAnswer, ...]`.
  - expect on the way, with no test edited: `486 passed`. JSON input, JSON output and
    both JSON Schemas are unchanged.
  - Then add two tests to `tests/contract/test_dossier.py`:
    - `test_parcels_and_answers_are_tuples`. Both fields of a loaded dossier are tuples.
    - `test_lists_of_python_objects_are_rejected`. Build `Dossier(**fields)` as in F33,
      with `parcels` and `answers` as lists. The errors are exactly two: type
      `tuple_type` at `parcels`, and at `answers`.
  - result: held. With the two fields typed as tuples and no test edited: `486 passed`.
    Compared with the committed list version, held in memory: both JSON Schemas are
    equal, `minItems: 1` included, and the JSON output is equal. Empty `parcels` is still
    rejected as `too_short`, and `dossier.answers.append(...)` raises `AttributeError`.
    Both new tests pass. They are in "The record as a whole".

- [x] **F36.** (tick a follow-up) In `_answers_fit_the_dossier`, name the parcel in the
      two errors. (N4)
  - Unpack once at the top of the loop: `county, apn = answer.parcel_id`.
  - `:113` becomes
    `f"answer {answer.layer} names a parcel not in parcels: county {county}, APN {apn}"`.
  - `:116` becomes
    `f"two answers for layer {answer.layer} on one parcel: county {county}, APN {apn}"`.
  - In `tests/contract/test_dossier.py`, tighten two matches. `:173` becomes
    `"not in parcels: county 04013, APN 50385012"`. `:178` becomes
    `"two answers for layer slope on one parcel: county 04013, APN 50385011"`.
    Leave `:210` matching `"not in parcels"`.
  - result: done. Each message reads as the item gives it. In the source each is one
    string written as two f-string pieces, split after its colon, to stay inside 88
    columns. Both tightened matches pass, and `:210` still matches "not in parcels".

- [x] **F37.** (check before [s-8fc4a3] leg a) Narrow the computed `worst_verdict`'s
      return type (`:87`) to
      `Literal[Verdict.FAIL, Verdict.FLAG, Verdict.PASS] | None`, and import `Literal`
      from `typing`. (N6)
  - Add `test_the_output_schema_names_the_three_ranked_verdicts` to
    `tests/contract/test_dossier.py`. In
    `Dossier.model_json_schema(mode="serialization")["properties"]["worst_verdict"]`,
    `anyOf` equals
    `[{"enum": ["fail", "flag", "pass"], "type": "string"}, {"type": "null"}]`.
  - Leave `worst_of`'s own return type and `RankedVerdict` as they are.
  - result: held. The test passes, and `anyOf` is as given. Each value `worst_verdict`
    can take, `fail`, `flag`, `pass` and null, dumps to JSON and to Python with warnings
    raised as errors, and loads back equal (tested).
  - seen on the way, for the review agent: two more places where a schema names all
    eight verdicts and the model takes three. The aggregate's `worst_verdict_by_layer`
    values are `$ref` `Verdict` or null, in the serialization schema and the validation
    schema. The dossier's input key `worst_verdict` is the same in the validation
    schema. Both come from `RankedVerdict`, whose `AfterValidator` a JSON Schema can't
    show. Nothing was changed for it: the line above says to leave `RankedVerdict`.
  - answer (review agent, 2026-10-08): both confirmed (tested). F44, at the head of
    TURN 7, closes them with a schema annotation on `RankedVerdict`. It changes no
    validation. It also takes back this item's `Literal` return type, which a type
    checker would have refused.

- [x] End of TURN 5. Run `uv run pytest -q` → expect `489 passed`.
  - result: held, on 2026-10-08. `489 passed`. `test_dossier.py` holds 65 tests. The
    files changed are `dossier.py` and `test_dossier.py`.

### TURN 6: D22, one door

- [x] **F42.** (check before leg b) Make the package root the one door. (D22)
  - `src/onebigmap/contract/__init__.py`:
    - Add the F42 paragraph to the docstring, between its first line and "Loading rule".
    - Replace the "Loading rule" paragraph with the second F42 block, which is two
      paragraphs. (N8, D23; added 2026-10-08, after TURN 2, from the note under F35)
      - The first changes one phrase: "tuples" becomes "plain tuples, such as
        coordinates".
      - The second is new. It says what is true of `parcel_id`: it also loads from an
        object, it always dumps as the array, and why that is left alone. Its last
        sentence is the decision's expiry, written as a fact and not as an instruction,
        so the comment stays true in the present tense.
    - No change to `answer.py`, and no new test (D23).
    - Import four more names: `RANKED_VERDICTS` from `dossier`, and `ContractModel`,
      `NAME_PATTERN` and `VERSION_PATTERN` from `fields`.
    - Add the four to `__all__`, and keep it sorted. It then holds 21 names.
  - `src/onebigmap/parcels/base.py:15` and `tests/parcels/test_base.py:8`: change the
    import to `from onebigmap.contract import Parcel`. The decision named `base.py`. Its
    test file has the same import, and the new test walks `tests` too.
  - expect on the way, with `test_loading.py` not yet edited: `489 passed`.
  - Then in `tests/contract/test_loading.py`:
    - Reword the docstring (`:1`): "The two rules in onebigmap.contract's docstring: how
      to load, shown on a Parcel and an answer, and where to import from."
    - Replace `test_the_package_exports` (`:29`). It now asserts three things:
      `__all__` has no repeats, `set(contract.__all__)` equals a set of the 21 names
      written out in the test, and every name is an attribute of the package. Put this
      comment on the set: "The public list. A name joins or leaves it only on purpose,
      with an edit here too."
    - Add `test_code_outside_the_contract_imports_from_its_root`. Walk every `.py` file
      under `src` and `tests` that has no folder named `contract` in its path. Today
      that is five files. Parse each with `ast`. Fail on any `import` or `from ... import`
      whose module name starts with `onebigmap.contract.`, and list the file and line.
      Assert the walk found at least one file.
  - result: held. With the source changed and `test_loading.py` not yet edited:
    `489 passed`. After its three edits: `490 passed`. Both docstring blocks are in
    `contract/__init__.py` line for line. `__all__` holds 21 names, sorted, with no
    repeats. The walk reads five files. C15's third search finds nothing, where it
    found 2.
  - the new paragraph's facts, tested before it went in: a `parcel_id` written as an
    object of its two field names loads as a `ParcelId`, in JSON mode and in Python
    mode. It dumps as the array, and equals the record loaded from the array. A number
    in place of either string is rejected, and so is a third item.
  - seen on the way, for the review agent: the walk passes
    `from onebigmap.contract import fields`. That line comes from the root, as the
    rule's first sentence asks, and then reaches a submodule and every name in it. The
    second sentence, "`__all__` is the list", doesn't allow that. One more condition
    would close it: each name imported from the root is in `__all__`. Nothing was added
    for it, because the item gives the test's rule.
  - answer (review agent, 2026-10-08): confirmed (tested), and your condition is the
    fix. F43, at the head of TURN 7, adds it.

F42 block, the docstring paragraph:

```python
Import rule: code outside `onebigmap.contract` imports from the package root only.
`__all__` is the list.
```

F42 block, the "Loading rule" paragraph and the one after it:

```python
Loading rule: anything read back from JSON (cache rows, recorded fixtures, saved API
responses, test data) goes through `Model.model_validate_json(text)`, never
`Model.model_validate(json.loads(text))`. The models are strict, and strict validation
of Python input rejects the strings JSON uses for dates, datetimes and enums, and the
arrays it uses for plain tuples, such as coordinates. `model_validate` is for Python
objects of the right types.

One exception: `parcel_id`. `ParcelId` is a NamedTuple, and Pydantic builds one from a
list in either mode, and also from an object of its two field names,
`{"county_fips": ..., "apn_normalized": ...}`. It always dumps as the array the spec
and the JSON Schema give, so the object form never spreads. That is left as it is
because this service writes every record it reads. The reason ends the day anything
outside the service writes LayerAnswer or Dossier JSON in, such as a GIS portal that
posts dossiers back.
```

- [x] End of TURN 6. Run `uv run pytest -q` → expect `490 passed`.
  - result: held, on 2026-10-08. `490 passed`. `test_loading.py` holds 5 tests. The
    files changed are `contract/__init__.py`, `parcels/base.py`,
    `tests/parcels/test_base.py` and `test_loading.py`.

### TURN 7: closing checks

F43 and F44 were added on 2026-10-08, after TURN 6. Do them before C14.

- [x] **F43.** (check before leg b) In `tests/contract/test_loading.py`, give
      `test_code_outside_the_contract_imports_from_its_root` one more condition: every
      name an outside file imports from `onebigmap.contract` is in `contract.__all__`.
      (D22; from the coding agent's note under F42)
  - Why: the walk passes `from onebigmap.contract import fields`. That line comes from
    the root, and then reaches every name in a submodule. The docstring's second
    sentence, "`__all__` is the list", doesn't allow it.
  - Collect the offenders in a second list, each as file, line and name, and assert
    that it is empty, beside the first assertion.
  - expect: `490 passed`, as before. Tested on a scratch copy: with
    `from onebigmap.contract import Parcel, fields` planted in `parcels/base.py`, today's
    test passes, and the test with the new condition fails.
  - What it still can't see: a name reached through the package object, as in
    `from onebigmap import contract` and then `contract.fields`. No outside file imports
    the package that way today.
  - result: held. `490 passed`, as before. The plant was checked without writing a
    file: the test was run with `parcels/base.py` read as if its import were
    `from onebigmap.contract import Parcel, fields`. The test as committed at TURN 6
    passes that, and the test with the new condition fails. It also fails for a name
    taken from the root that isn't public, `LayerKey`. The second list reports each
    offender as file, line and name, such as `src/onebigmap/parcels/base.py:15 fields`.
    The test's comment says what the walk still can't see.

- [x] **F44.** (check before [s-8fc4a3] leg a) In `src/onebigmap/contract/dossier.py`,
      make `RankedVerdict` state its own JSON Schema, and use it for the computed field.
      (N6; from the coding agent's note under F37)
  - Replace the `RankedVerdict` line (`:51`) with the F44 block, and add
    `WithJsonSchema` to the `pydantic` import.
  - Change the computed `worst_verdict`'s return type from the `Literal` to
    `RankedVerdict | None`, and drop `Literal` from the `typing` import. F37's test still
    passes, because the schema it reads is the same.
  - Why: two more schemas name all eight verdicts where the model takes three. They are
    the aggregate's `worst_verdict_by_layer` values, in both schema modes, and the
    dossier's input key `worst_verdict`, in the validation schema. A JSON Schema can't
    show an `AfterValidator`, so the type names the three itself. Validation doesn't
    change (tested).
  - Why `RankedVerdict` doesn't become a `Literal`: tested, a `Literal` takes a plain
    `"pass"` in Python mode and turns it into the member. The strict enum refuses that
    today.
  - Why the return type changes too: `worst_of` returns `Verdict | None`, and a type
    checker won't accept that where the `Literal` is promised (untested: pyright isn't
    installed yet, [h-f7478e]). To a type checker `RankedVerdict` is `Verdict`.
  - Add `test_every_schema_names_the_three_ranked_verdicts` to
    `tests/contract/test_dossier.py`. For each schema mode, read
    `Dossier.model_json_schema(mode=mode)`. Two places have `anyOf` equal to
    `[{"enum": ["fail", "flag", "pass"], "type": "string"}, {"type": "null"}]`: the one
    entry under `["$defs"]["Aggregate"]["properties"]["worst_verdict_by_layer"]["patternProperties"]`,
    and `["properties"]["worst_verdict"]`.
  - expect on the way, with the source changed and no test added: `490 passed`.
  - expect: `491 passed`. The new test fails on today's code (tested).
  - result: held. With the source changed and no test added: `490 passed`. After the
    test: `491 passed`. The block is in `dossier.py` line for line. F37's test passes
    unedited. The new test fails on `dossier.py` as committed at TURN 6, and passes on
    this one (tested in memory).
  - what changed in the two schemas, compared key by key with that committed file: the
    three places that named all eight verdicts now name the three. One more key moved.
    The output schema's `worst_verdict` loses the `title` that F37's `Literal` had given
    it. Before the review it had none, so it is back as it was.
    - answer (review agent, 2026-10-08): agreed, and nothing to do. At `0fdcb50` the key
      read `anyOf` and `readOnly` with no `title`, and at `3212eb0` it reads the same
      two keys (both measured).
  - validation is unchanged (tested). Nine JSON values for `worst_verdict`, from `pass`
    to `true`, are accepted or rejected with the same error types as before. A plain
    `"pass"` keyword is still refused in Python mode, as `is_instance_of`.

F44 block:

```python
RankedVerdict = Annotated[
    Verdict,
    AfterValidator(_ranked),
    # A JSON Schema can't show the validator, so the type names the three itself.
    WithJsonSchema(
        {"enum": [verdict.value for verdict in RANKED_VERDICTS], "type": "string"}
    ),
]
```

- [x] **C14.** (tick a follow-up) Run
      `uv run pytest tests/contract/test_dossier.py --cov=onebigmap.contract.dossier --cov-branch --cov-report=term-missing`.
  - expect: 100%, with nothing under Missing and 0 under BrPart: 74 statements and 22
    branches, from 66 tests.
  - [c] → this item's expect. From the coding agent, at TURN 5: settle this before TURN 7. Run early, the
    command gives 100%, nothing under Missing, 0 under BrPart, 22 branches and 65 tests,
    and 74 statements, where this item expects 73. The extra one is
    `found = " and ".join(counties)`. F39's block gained that line when it was rewrapped,
    after the count was taken. With the county error written as it first was, the same
    file counts 73 (tested in memory, with coverage's own parser). Say whether the
    expected count becomes 74.
    - answer (review agent, 2026-10-08): yes, 74. Your diagnosis is right. The count
      was taken before F39's block was rewrapped, and the rewrap added one statement.
      Measured again at `752731b`: 74 statements, 22 branches and 100%, from 65 tests.
      F44 adds one test and no statement, so after it the command reports 66 tests.
  - result: held. 100%, nothing under Missing, 0 under BrPart, 74 statements and 22
    branches, from 66 tests.

- [x] **C15.** (tick a follow-up) Look for leftovers. Each count beside "before" is
      today's.
  - run: `git grep --untracked -nE 'rejects\([a-z_]+\)$' -- ':/tests/contract/test_dossier.py'`
    - expect: no hits. Before: 3. Positive control: the same pattern on
      `':/tests/contract/test_parcel.py'` finds 15 calls.
  - run: `git grep --untracked -n -e '_derived_fields_agree' -e 'model_fields_set' -- ':/src'`
    - expect: no hits. Before: 2.
  - run: `git grep --untracked -nE 'onebigmap\.contract\.[a-z_]+ import' -- ':/src/onebigmap/parcels' ':/tests/parcels' ':/tests/test_smoke.py'`
    - expect: no hits. Before: 2.
  - run: `git grep --untracked -nE 'list\[(Parcel|LayerAnswer)\]' -- ':/src/onebigmap/contract/dossier.py'`
    - expect: no hits. Before: 2.
  - run: `git grep --untracked -n 'test_one_apn_in_two_counties_is_two_parcels' -- ':/tests'`
    - expect: no hits. Before: 1.
  - run: `git grep --untracked -nE '^ *from \.' -- ':/src' ':/tests'`
    - expect: no hits, before and after. The walk in F42 reads absolute imports only.
  - run: `git grep --untracked -n 'Literal' -- ':/src/onebigmap/contract/dossier.py'`
    - expect: no hits, once F44 is in. Before F44: 2.
  - result: held, all seven. Each search finds nothing. The positive control finds 15
    calls in `test_parcel.py`. The seventh search found 2 at `752731b`, before F44.

- [x] **C13.** (tick a follow-up) The review agent runs this one, not the coding agent.
      Plant each defect below in a scratch copy, one at a time, and run the suite.
  - expect: every one fails at least one test. On the scratch build each failed the
    tests named.

  | Plant | Where | Fails |
  |---|---|---|
  | `answers` needs at least one item (M2) | `dossier.py` | `test_no_answers_gives_a_null_worst_verdict_and_eight_zeros` |
  | the dossier's `threshold_set` takes any string (M3) | `dossier.py` | `test_the_dossiers_own_threshold_set_follows_the_grammar` |
  | `aggregate`, `assembled_at` or `answers` gains a default (M4–M6) | `dossier.py` | `test_every_stored_key_is_required` |
  | both summaries read the first parcel only (M13) | `dossier.py` | `test_the_summaries_pool_every_parcel` |
  | the repeat check removed | `dossier.py` | `test_the_same_parcel_twice_is_rejected` |
  | the county check removed | `dossier.py` | `test_parcels_in_two_counties_are_rejected` |
  | either input check removed | `dossier.py` | the disagreement tests for that key |
  | `info.data["answers"]` read with no guard | `dossier.py` | `test_a_broken_answer_is_the_only_error_reported` |
  | a validator returns the input, not None | `dossier.py` | `test_a_dumped_dossier_loads_back_equal` |
  | `answers` declared below the two `*_given` fields | `dossier.py` | five disagreement tests |
  | tuples back to lists | `dossier.py` | `test_parcels_and_answers_are_tuples`, `test_lists_of_python_objects_are_rejected` |
  | the return type back to `Verdict` | `dossier.py` | `test_the_output_schema_names_the_three_ranked_verdicts` |
  | the orphan message loses its parcel | `dossier.py` | `test_an_answer_for_a_parcel_not_in_parcels_is_rejected` |
  | a name leaves `__all__`, or an export is dropped whole | `__init__.py` | `test_the_package_exports` |
  | `base.py` imports `Parcel` through `onebigmap.contract.parcel` | `parcels/base.py` | `test_code_outside_the_contract_imports_from_its_root` |
  | `base.py` imports a name from the root that isn't in `__all__` | `parcels/base.py` | `test_code_outside_the_contract_imports_from_its_root` |
  | the schema annotation removed from `RankedVerdict` | `dossier.py` | `test_every_schema_names_the_three_ranked_verdicts`, `test_the_output_schema_names_the_three_ranked_verdicts` |

  - Run early by the review agent, at `752731b`, after TURN 6. The first fifteen rows
    are 19 plants, and each failed the tests named. The row before last passed all
    490: it is the gap F43 closes. C13 is ticked once F43 and F44 are in and the last
    two rows have been planted. On a scratch copy with both items applied as written,
    each of those two rows failed the tests named.
  - result (review agent, 2026-10-08): held, at `3212eb0`, the finished code. The
    suite is at `491 passed`. The table's 17 rows are 21 plants, and each one fails at
    least one test, the last two rows included. "The return type back to `Verdict`"
    now fails both schema tests, since F44 added the second.

- [x] **P21.** (tick a follow-up) Close the record.
  - In `docs/sprints/remaining/sprint-faab97-foundation.md`, tick each line of the
    2026-10-08 Follow-up list, checking it at the code first.
  - In the 2026-10-06 list, replace the last line, which starts "Give
    `tests/contract/test_parcel.py` and `tests/contract/test_dossier.py`", with the P21
    line. Leave it unticked.
  - Tick each item in this checklist.
  - result: done, apart from one box. Each of the seven lines of the 2026-10-08 list was
    checked at the code and then ticked: by the tests behind it, 30 cases that pass, and
    by a probe of each decision. D18's second sentence was checked too: two answers for
    `slope` with `layer_version` `1` and `2` load in one dossier. The P21 line replaced
    the last line of the 2026-10-06 list, and is unticked there. Its copy in the block
    below now reads `[c]`. Every box in this checklist is ticked except C13, which is
    the review agent's.
  - seen on the way, for the review agent: the 2026-10-08 list names D17 to D22 and F32
    to F38. It doesn't name D23, F43 or F44, which came after it was pasted. A line that
    would cover them: "D23: A `parcel_id` written as a JSON object stays accepted, and
    the package docstring says why. The import test also holds every name taken from
    the root to `__all__`, and `RankedVerdict` states its own JSON Schema, so every
    schema names the three ranked verdicts: F43 and F44 in
    `docs/sprints/reviews/r-faab97-a-foundation-dossier.md`." Nothing was added.
    - answer (review agent, 2026-10-08): right, the list was pasted before those three
      existed. P25, below, adds your line as two, one for the decision and one for
      the two fixes.

P21 block:

```markdown
- [c] Give `tests/contract/test_parcel.py` the `rejects_at` helper, then make `match` required in its `rejects`. 15 calls pass no match today, so each passes for any error at all ([h-648b9a]). `test_dossier.py`'s half is done: F38 in `docs/sprints/reviews/r-faab97-a-foundation-dossier.md`.
```

- [x] **P25.** (tick a follow-up) In `docs/sprints/remaining/sprint-faab97-foundation.md`,
      add the two P25 lines to the end of the 2026-10-08 Follow-up list. (D23, F43,
      F44; added 2026-10-08, after TURN 7, from the coding agent's note under P21)
  - result: pasted by the review agent on 2026-10-08, with both boxes ticked. D23's
    paragraph is at `contract/__init__.py:13`, and C13 shows F43 and F44 hold.

P25 block:

```markdown
- [c] D23: A `parcel_id` written as a JSON object stays accepted, and the package docstring says why. No change to `answer.py`.
- [c] Hold every name that outside code imports from the contract's root to `__all__`, and name the three ranked verdicts in every JSON Schema: F43 and F44 in `docs/sprints/reviews/r-faab97-a-foundation-dossier.md`.
```

- [x] End of TURN 7. Run `uv run pytest -q` → expect `491 passed`.
  - result: held, on 2026-10-08. `491 passed`. `test_dossier.py` holds 66 tests and
    `test_loading.py` holds 5. The files changed are `dossier.py`, `test_dossier.py`,
    `test_loading.py` and the sprint file.

### Follow-ups from the maintainer's read of the teaching notes

Done by the review agent on 2026-10-08, at the maintainer's word, after the checklist
closed. Each is comments, docstrings or docs. The suite stayed at `491 passed` after each
commit, and `dossier.py` is still at 74 statements and 22 branches, all covered.

- [x] **F31.** `src/onebigmap/contract/dossier.py` has a module docstring that says what
      the file builds, in reading order, and `worst_of` and `count_verdicts` each say
      they read their iterable once (N5, E4). Commit `bfe4a20`.
  - The same commit adds a comment above the two helpers that says why they carry no
    leading underscore, and five short comments that mark when each part of the file
    runs: import time, load time, read time and dump time.
- [x] `tests/contract/test_loading.py`'s docstring says why its tests sit apart from the
      model tests: both rules belong to the whole package. Commit `825372b`.
- [x] The field guide has a section, "Dossiers (worst verdict, counts, digests)": four
      paragraphs and a table of five lines that look wrong and aren't. Three pointers
      lead to it from source: the `dossier.py` docstring, `RANKED_VERDICTS`, and
      `FileDigest` in `fields.py`. Commit `541e7e8`.
- [x] `README.md` opens with the problem, what the service does, what a dossier is and
      what that buys. `docs/design.md`'s problem section gains the same clock and the
      dossier, and `docs/ESSAY.md` gains one paragraph that names the dossier. Commit
      `d315ecc`.
  - The clock is site control. FERC's model procedures ask for evidence of it over 90%
    of a large generator's site when a request is filed, and all of it at the
    facilities study agreement. Read in FERC's own text: the pro forma LGIP, sections
    3.4.2 and 8.1.
- [x] The comment above `worst_of` and `count_verdicts` carries a cleanup marker that
      names [s-faab97-e], the first planned caller, and says nothing outside the file
      calls them yet. Leg e's Done-when has the line that proves the marker expired.
      Commit `96c6b3a`.
- [x] [s-dd0946] leg b redraws the contract's import graph as
      `docs/contract-import-graph.svg`, once the code has stopped moving. A first
      drawing is in the maintainer's teaching notes. Commit `8f65ead`.

### Already tracked, and handled by design

- already tracked: [s-faab97] leg a Follow-up, last line. `rejects_at` and a required
  `match` for `test_parcel.py` and `test_dossier.py` (E19). F38 takes this file's half.
- already tracked: [h-648b9a]. `match` on a short word passes for any Pydantic error.
- already tracked: [t-06dd86] and [h-b5016f]. Frozen stops assignment only, and
  `model_copy(update=...)` skips validation. D20 turns the Dossier's two lists into
  tuples, and both items stay as filed.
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
- https://www.ferc.gov/sites/default/files/2024-08/LGIP.pdf — FERC's pro forma LGIP: site control defined, 90% in section 3.4.2, 100% in section 8.1 (the README's problem statement)
- https://www.federalregister.gov/documents/2023/09/06/2023-16628/improvements-to-generator-interconnection-procedures-and-agreements — Order No. 2023: docket RM22-14-000, 88 FR 61014, in force 2023-11-06 (the README's problem statement)
