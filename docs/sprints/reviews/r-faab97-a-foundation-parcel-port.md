# Review Notes

r-faab97-a-foundation-parcel-port.md

Review of `src/onebigmap/parcels/__init__.py`, `src/onebigmap/parcels/base.py` and
`tests/parcels/test_base.py`, leg a of [s-faab97], on 2026-10-10. The repo was at
`16cc364`. All three files came from `d474559`, and the last commit to touch any of them
is `752731b`.

- Evidence for every item is in `e-faab97-a-foundation-parcel-port.md`, beside this file.
  E, N, I and M numbers point into it.
- "Tested" means run that day on Python 3.14.4, Pydantic 2.13.5 and pytest 9.1.1, in a
  scratch copy outside the repo. Pyright is 1.1.414, run with `uvx`. Nothing in the repo's
  source or tests changed.
- IDs continue this leg's series. D1–D23, C1–C15, F1–F44 and P1–P25 belong to this leg's
  earlier reviews.
- This file holds two things: the decisions, and the coding agent's checklist. All nine
  decisions were answered on 2026-10-10, and the checklist was compiled from them. The
  new items are P26–P36, F45–F53 and C16–C20. F54 was added on 2026-10-12, from a flag
  the coding agent raised at TURN 4, and F55 on 2026-10-15, from one raised at TURN 5b.
  F56 was added on 2026-10-15, from one raised at TURN 5c.
  D33 and D34 were asked and answered on 2026-10-15, from the learning turn. Their
  items, P37–P40, F57 and C21, are in the two follow-up checklists at the end. D33 was
  corrected the same day: `layers/` keeps `base.py`. P41 and P42 carry the correction.

## Vocabulary

RNU = Read and Understand
`[r]` = a reminder of a command expected to be *r*epeated during the review process
`[c]` = a marker that shows that the item was conceived here, but *c*aptured in the
  place it should be done (housekeeping, techdebt, a sprint)
`[!]` = there's an issue, had to stop. Help needed. (usually spawns a separate or
    nested item tree).

## Decide

None of these blocks the demo. The port matches the spec signature for signature, and the
demo loads one adapter in one county.

Three change leg a's own files or the spec block they copy, so they should be answered
before this review's seal: D24, D28 and D29. The other six each name the leg they should
be settled before. A yes to D24, D27, D30 or D31 is a spec edit first, then code.

- [x] **D24.** Decide: does `Page.parcels` become `tuple[Parcel, ...]`? My recommendation:
      yes, because `Page` is declared frozen and the list inside it isn't, and D20 already
      made the Dossier's two lists tuples for the same reason.
  - Status: answer before the seal. It changes the spec's code block, `base.py:23` and
    `test_base.py:72`.
  - Evidence: E7. Tested: `page.parcels.append(x)` works on a frozen `Page`, pyright
    accepts it, and `hash(page)` raises `TypeError: unhashable type: 'list'`.
  - What a no means: `Page` stays as the spec has it. Then the honest options are to drop
    `frozen=True`, or to keep it and say in the docstring that it stops reassignment
    only. [t-06dd86] holds the same gap for `detail` and `caveats`.
  - Cost of a yes: no adapter exists yet, so nothing is rewritten. Each adapter builds its
    page once, with `tuple(...)`. `get_by_point` keeps returning `list[Parcel]`: it is a
    bare return value and nothing calls it frozen.
  - Tested: with the change made, one test fails, `test_page_fields`, and 490 pass (M15).

- [x] **D25.** Decide: do `name`, `version` and `coverage` stay plain writable attributes
      in the protocol? My recommendation: yes for now, with a Watch line for [s-8df673]
      leg b naming the two adapter shapes that satisfy it, because both planned adapters
      fit and loosening the protocol later breaks no adapter.
  - Status: check before [s-8df673] leg b, which writes the first adapter.
  - Evidence: E11 and the type-check probe. `name: str` in a `Protocol` declares an
    attribute the caller may assign to. Pyright accepts an adapter with plain class
    attributes (`name = "maricopa"`) or attributes set in `__init__` (the `regrid` stub,
    which reads `coverage` from app config). It rejects `ClassVar`, `Final`, a read-only
    `@property` and a frozen dataclass.
  - What a no means: the protocol declares the three as read-only properties. The frozen
    dataclass and the `@property` adapter then pass; `ClassVar` and `Final` still don't
    (tested). The spec's code block grows by six lines, and `test_the_protocol_attributes`
    is rewritten, since `get_type_hints` no longer sees the three.
  - Nothing in the spec has the engine assign to any of the three.

- [x] **D26.** Decide: may an adapter class inherit from `ParcelSource`? My
      recommendation: no. Adapters are plain classes that match the protocol by shape, and
      `base.py` says so, because an inherited method that was never written runs the
      protocol's empty body and returns `None`.
  - Status: check before [s-8df673] leg b. The `regrid` stub is the likeliest class to
    inherit, and the spec has it raise `NotImplementedError` "from every method".
  - Evidence: N1, E17. Tested: a class that inherits and implements nothing instantiates,
    and `await source.get_by_bbox(...)` returns `None`. Pyright catches it where the class
    is instantiated. No test would, and pyright isn't standing yet ([h-f7478e]).
  - What a no to the recommendation means: inheriting is allowed. Then the Watch line says
    every adapter is instantiated somewhere pyright reads, and [h-f7478e] lands before
    [s-8df673] leg b.
  - Either way, leg b owes one test per adapter class: each of the protocol's nine members
    (`typing.get_protocol_members(ParcelSource)`) is defined on the adapter itself.

- [x] **D27.** Decide: what is the smallest `limit`, and who rejects a smaller one? My
      recommendation: `limit` is at least 1 at the port, the caller guarantees it, and the
      API answers 422 for a limit under 1, because the spec already puts the upper bound
      at the route and the layers pass constants.
  - Status: check before [s-8fc4a3] leg a (the routes) and [s-8df673] leg b (the first
    paging method).
  - Evidence: E5. Spec, HTTP API: "a limit over its maximum" is a 422. No document gives
    a minimum, and the port section says nothing about `limit` of 0 or below.
  - What a no means: each adapter decides what `limit=0` returns. For ArcGIS,
    `resultRecordCount=0` is the adapter's to interpret, and two adapters may differ.
  - A yes is two spec edits: one sentence under the port's Situation table, and "a limit
    under 1" in the 422 row.

- [x] **D28.** Decide: do the port's tests read the signatures from the spec, or keep the
      hand-typed `SPEC` table? My recommendation: add one test that parses the spec's
      Parcel source port code block and compares it with `base.py`, because the suite
      already does this for the models and a changed spec passes all 491 today.
  - Status: answer before the seal. Tests only.
  - Evidence: E16, M16, M17. `test_base.py:11-28` was typed from the spec once. Changing
    `get_by_deed` in the spec passes every test. `tests/contract/test_spec_tables.py`
    parses the spec's tables for `Parcel`, `LayerAnswer` and `Dossier`.
  - Tested: a parse of the spec's block and of `base.py` gives the same six signatures
    today, so the new test starts green.
  - What a no means: the `SPEC` table stays the only check, and the comment above it says
    it was copied by hand and when.
  - If yes, a second choice follows: keep `SPEC` as well, or let the parsed block replace
    it. I'd keep it. It reads types as objects (`Parcel | None`), and the parsed block
    reads them as text.

- [x] **D29.** Decide: what does `base.py` say in its docstrings, given that the spec
      holds the same facts? My recommendation: keep the Situation table in the module
      docstring and pin it to the spec with a test, and give each method one line from the
      spec's Returns table, because an adapter author reads this file and nothing shows
      them the rules today.
  - Status: answer before the seal. It is the docstring the g- note asks for.
  - Evidence: N3, N5, E4, E6. The module docstring equals the spec's table today
    (tested), and deleting a row passes all 491 (M8, M9). None of the six methods has a
    docstring. The Returns table ("may over-return", "newest sale first", "on or after
    `since`") is in no source file.
  - What a no means: the module docstring points at the spec section and carries only
    what the spec can't: how to write an adapter (D26), how to raise (D30).
  - Blocked on one thing: the docstring ADR draft the g- note names is outside this
    session's whitelist. I haven't read it, and my recommendation may not match it.

- [x] **D30.** Decide: does the spec say how an adapter raises `SourceUnavailable`? My
      recommendation: yes, one sentence: the message starts with the adapter's `name`, and
      the upstream error is chained with `raise ... from`. The class stays bare.
  - Status: check before [s-8df673] leg a, which writes the client that raises it.
  - Evidence: E9, N6. A layer's `method` is `request failed: <error class>`, the class
    name alone. Every failure crossing the port is one class, so a timeout, a 429 and a
    500 all read `request failed: SourceUnavailable`. What went wrong upstream survives
    only in the message and in `__cause__`.
  - Tested: `raise SourceUnavailable("maricopa: read timed out") from error` keeps
    `__cause__` as the `TimeoutError`.
  - What a no means: each adapter author chooses. A bare `raise SourceUnavailable()` has
    an empty message (tested), and the layer's caveat has nothing to say.

- [x] **D31.** Decide: what does `comps` do with a deed whose `get_by_deed` page comes
      back truncated? My recommendation: drop the group and count it in the truncation
      caveat, because a partial page undercounts the deed's acres and overstates price per
      acre, the error the layer exists to remove.
  - Status: check before [s-973fce] leg b (`comps`). It doesn't touch the port.
  - Evidence: I1, I3. Spec, `comps` step 4 calls `get_by_deed(..., limit=2000)` and sums
    acres over the result. The caveat list says "when results were truncated". Step 4's
    drop rules don't mention a truncated page.
  - What a no means: the group stays, with the caveat. The number is then a known
    overstatement that reads like the others.
  - The demo deed has 61 parcels, far under 2,000.

- [x] **D32.** Decide: is the merge rule for point and bbox lookups across adapters
      written now, or filed? My recommendation: file it as tech debt, because the demo
      loads one adapter and the rule has no caller until a second one loads.
  - Status: tech debt. Check before a second adapter is loaded in one process.
  - Evidence: E13. Spec, Routing: point and bbox lookups "go to every loaded adapter, and
    the results are merged". It doesn't say whether `limit` applies per adapter or to the
    merged result, how `truncated` combines, or what happens to a parcel two adapters both
    return.
  - What a no means: the rule goes into the spec's Routing paragraph now, and [s-8df673]
    leg b tests it with two fake adapters.

Added 2026-10-15, from the maintainer's questions in the learning turn:

- [x] **D33.** Decide: rename `parcels/base.py` to `parcels/port.py` now, and plan
      `layers/port.py` for leg e? My recommendation: yes, now, while the tests and the
      mutation runs are fresh, because the code-layout ADR draft names the port file
      `port.py` and its sibling rule gives every feature folder the same shape.
  - Status: check before the seal.
  - Evidence: the code-layout ADR draft (sprinter-kit `1738e8e`), Decision 4 and the
    sibling rule. Outside the review files and the history, `base.py` is named in four
    places: the README tree (twice), leg a's done-when, and leg e's done-when.
  - Also: the README gets the line the ADR draft asks for, "Ports and adapters,
    packaged by feature."
  - What a no means: `base.py` stays, and the ADR draft notes one-big-map as the
    exception.
  - Corrected 2026-10-15, after the design agent's read: `Layer` is not a port. The swap
    test: remove one `ParcelSource` adapter and another answers the same question;
    remove one layer and its answer is gone. `Layer` is an extension point, and its file
    stays `base.py`. The recommendation above came from the code-layout draft's sibling
    rule, which said every feature folder holds a `port.py`. That rule and the
    vocabulary draft are fixed in sprinter-kit `afef63a` and `7119990`.

- [x] **D34.** Decide: does the spec's Returns table get a row for `get_by_bbox`? My
      recommendation: yes, because every ArcGIS query here uses
      `esriSpatialRelIntersects`, the docstring wants to say "intersects", and the spec
      says nothing.
  - Status: check before the seal.
  - Evidence: spec, Parcel source port, the Returns table has rows for the other four
    lookups that return many parcels; ArcGIS REST conventions, `spatialRel`.
  - What a no means: the docstring says only what the signature does.

Added 2026-10-17, from the docstring turn:

- [x] **D35.** Decide: does the spec's `get_by_point` row say "intersects" instead of
      "contains"? My recommendation: yes. The adapter sends
      `esriSpatialRelIntersects`, so a point on a shared lot line returns both
      neighbors, and a polygon does not "contain" a point on its own boundary. The
      `get_by_bbox` row and the field guide already say "intersects".
  - Status: check before the seal.
  - Evidence: spec, ArcGIS REST conventions, `spatialRel`; field guide, Parcel sources,
    "ArcGIS "intersects" counts a touch"; Esri, esriSpatialRelEnum.
  - What a no means: the row keeps "contains", and the docstring says "contains" too.

## Decisions

D24	Yes, make Page.parcels a tuple
D25	Yes, keep them as plain writable attributes for now
D26	No inheritance, plus one catch on the test the agent proposes
D27	Yes, limit is at least 1, and the API rejects anything smaller with a 422
D28	Yes, parse the spec, and let the parsed block replace the hand-typed SPEC table
D29	see instructions -- I'll compare
D30	Yes, and keep request parameters out of the message
D31	Drop the group
D32	File it as tech debt
D33	Yes, rename now, plan layers/port.py too, and add the README line (2026-10-15)
	Corrected (2026-10-15): rename parcels/base.py only. Layer is an extension point and keeps base.py
D34	Yes, add the row (2026-10-15)
D35	Yes, say intersects, and name the lot-line case (2026-10-17)

### D24 and D25: the Page and the protocol attributes

D24 follows D20's reasoning: something that claims to be frozen shouldn't hold a list you can still change. For D25, switching to read-only properties later would loosen the protocol, since a plain attribute satisfies a read-only property too. So waiting costs nothing.

- [c] Spec code block, base.py:23 and test_page_fields: Page.parcels becomes tuple[Parcel, ...] → P26, F49
- [c] Watch for [s-8df673] leg b (first adapter): build each Page once with tuple(...); get_by_point keeps returning a list → P33
- [c] Watch for [s-8df673] leg b: set name, version and coverage as class attributes or in __init__. ClassVar, Final, @property and frozen dataclasses don't satisfy the protocol → P33
D26: no inheritance

One catch on the proposed test: typing.get_protocol_members only exists from Python 3.13 on. I checked: 3.12 doesn't have it. If the project is still pinned to 3.12, use typing_extensions.get_protocol_members, which is already installed with Pydantic.

- [c] base.py docstring: adapters are plain classes that match ParcelSource by shape. Never subclass it: an unwritten method would run the protocol's empty body and return None → F53
- [c] [s-8df673] leg b, one test per adapter class: each of the nine protocol members is defined on the class itself, and ParcelSource is not in its __mro__ (get_protocol_members comes from typing_extensions on 3.12) → P33

### D27: limit at least 1

- [c] Spec, under the port's Situation table: "`limit` is at least 1. Callers guarantee it, and adapters may assume it." → P27
- [c] Spec, HTTP API 422 row: "a limit under 1 or over its maximum" → P28
- [c] Watch for [s-8fc4a3] leg a (routes): declare each limit with both bounds, e.g. Query(ge=1, le=2000) → P34

### D28: the parsed block replaces SPEC

If both are kept, every spec change to a signature means three edits: the spec, base.py and the hand-typed table. And the table catches nothing the parse doesn't. You can keep the agent's reason for wanting SPEC, comparing types as objects rather than text. Evaluate the parsed annotation text in base.py's namespace and compare the result with get_type_hints. The spec stays the one source.

- [c] Test: parse the spec's Parcel source port code block, eval each annotation in onebigmap.parcels.base's namespace, compare with get_type_hints for all six methods → F51
- [c] Delete the hand-typed SPEC table at test_base.py:11-28 → F51

###  D29: what base.py's docstrings say

Write you recommendation first and put it in the l- doc for me to review as I'm learning.
Then, read the ADR draft: `~/repos/sprinter-kit/docs/sprints/drafts/s-b45e6c-adr-NNN-docstrings.md`
. I whitelist this doc when you reach this step. Write a 2nd docstring draft based on the ADR
guidelines and put that in another block in the l- doc. Finally, compare them and make recommendation
on should anything be added to the ADR draft.

I'll take your recommendation: keep the Situation table in the module docstring and pin it to the spec with a test, and give each method one line from the spec's Returns table, because an adapter author reads this file and nothing shows them the rules today.

I'll decide on the longer draft of the docstring and learning comments later on in this process.

### D30: how adapters raise SourceUnavailable

Yes, with two additions:

The layer needs to carry the message forward, or the chain stops at the port.
The message must never include request parameters. Caveats reach the CSV's Flags column, which the export rule doesn't gate, and an owner search carries a name.

- [c] Spec, Parcel source port: "Raise SourceUnavailable with a message that starts with the adapter's name, `raise SourceUnavailable("maricopa: read timed out") from error`. The message never includes request parameters: caveats reach the CSV's Flags column, and an owner query carries a name." → P27, P31
- [c] Spec, Verdicts: an unavailable answer's caveat is the exception's message → P29
- [c] Watch for [s-8df673] leg a (the client): test the message prefix and that __cause__ is kept → P33

### D31: drop the truncated group

- [c] Spec, comps step 4: add "or when its get_by_deed page is truncated" to the drop rules. The existing "groups were dropped" caveat counts it → P30, P31, P35

### D32: file it

- [c] [t-<id>] Write the merge rule for point and bbox lookups across adapters. The spec's Routing paragraph says the results "are merged" but not whether `limit` applies per adapter or to the merged result, how `truncated` combines, or what happens when two adapters return the same parcel. It waits because the demo loads one adapter, so the rule has no caller. Lands before a second adapter loads in one process, likely with Option C: put the rule in the spec's Routing paragraph and test it in [s-8df673] with two fake adapters. → P32
      (Found during [s-8df673] review, 2026-10-10.)

### D33: rename base.py to port.py

- [c] README: the tree names `parcels/port.py` and `layers/port.py`, and the Repo structure section says "Ports and adapters, packaged by feature." → P37
- [c] Sprint file, leg a's done-when: the port imports from `onebigmap.parcels.port` → P38
- [c] Sprint file, leg e's done-when: the layer protocol imports from `onebigmap.layers.port` → P39
- [c] Rename the module and its test file, with history → F57, C21
- [c] Correction: the README line says which file marks a port and which an extension point, and the tree's `layers/` entry is `base.py` again → P41
- [c] Correction: leg e's done-when names `onebigmap.layers.base` again → P42 (supersedes P39)

### D34: a Returns row for get_by_bbox

- [c] Spec, Parcel source port, Returns table: a `get_by_bbox` row → P40

### D35: get_by_point says intersects

- [c] Spec, Parcel source port, Returns table: the `get_by_point` row says "intersects" and names the lot-line case → P43
- [c] port.py, `get_by_point`'s docstring says the same. Written in the docstring turn with the maintainer, not a checklist item.

## Agent Checklist

Compiled 2026-10-10 from D24–D32 and the `e-` file's findings. Every "expect" below was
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
8. Line numbers are as the files stood at `21c49ea`, before any edit here. They drift as
   you go, so find the place by the name or text beside the number.
9. The project runs on Python 3.14 (`pyproject.toml`). `typing.get_protocol_members` and
   `typing.is_protocol` come from `typing`. No `typing_extensions` fallback. The note
   under D26 about 3.12 doesn't apply here.
10. The docstrings in `base.py` get two sentences from this checklist (F53) and nothing
    else. The maintainer and the review agent write the fuller module, class and method
    docstrings afterward. Don't add method docstrings.
11. Suite counts assume the tests are written as listed: one function per name. Split a
    test another way and your count differs. What must hold is no failures, and the named
    tests.

Nothing here blocks the demo. Each status says what the item must land before.

| Turn | Holds | Suite at the end |
|---|---|---|
| 1 | docs | 491 passed. No test reads what changes yet |
| 2 | test gaps, tests only | 492 passed |
| 3 | D24: the tuple. `__all__` | 493 passed |
| 4 | D28: the tests read the spec's code block | 494 passed |
| 5 | D29: the docstring's table is held to the spec. Two sentences | 495 passed |
| 5b | F54: the tests read the spec's class lines and argument lists | 495 passed |
| 5c | F55: the tests read what else a class body in the spec holds | 495 passed |
| 5d | F56: only a stub body is skipped | 495 passed |
| 6 | closing checks and ticks | 495 passed |

Between TURN 1 and TURN 3 the spec says `tuple[Parcel, ...]` and `base.py` says
`list[Parcel]`. That is expected: the spec moves first, and no test compares the two
until TURN 4.

Three places where this checklist goes one step past a decision's words. Each is marked
"added when compiled" on its item, for the maintainer to strike if it's wrong:

- P27 and P31 split D30's sentence. The rule goes in the spec. Its reason goes in
  design.md, as the spec's header requires ("If you are about to write the word
  *because*, it goes in the other file").
- P29 limits "the caveat is the exception's message" to `SourceUnavailable`. Other
  exceptions a layer catches come from HTTP libraries, and such a message can hold the
  request URL with its query string.
- F51 reads the attributes, `Page` and `BBox` from the spec's block too, not only the six
  methods. With the hand-typed table gone, they need a source.

### TURN 1: docs

- [x] **P26.** (check before the seal) In `docs/interface-spec.md`, under
      "## Parcel source port", in the code block (`:182`), change `Page`'s first field.
      (D24)
  - expect: the line reads `    parcels: tuple[Parcel, ...]`. `get_by_point` on `:193`
    still returns `list[Parcel]`. Suite: 491 passed.
  - result: done. `:182` reads `    parcels: tuple[Parcel, ...]`, and `get_by_point` on
    `:193` still returns `list[Parcel]`. 491 passed, before TURN 1 and after all of it.

- [x] **P27.** (check before [s-8df673] leg a) In `docs/interface-spec.md`, under
      "## Parcel source port", add the P27 block after the Situation table (`:205`),
      with one blank line above and below it, before the `| Method | Returns |` table.
      (D27, D30)
  - added when compiled: D30's text carried its reason. The reason is P31's.
  - expect: two bullets between the two tables. No test reads them.
  - result: pasted as `:207` and `:208`. With the blank line on each side, they are all
    that sits between the two tables.

P27 block:

```markdown
- `limit` is at least 1. Callers guarantee it, and adapters may assume it.
- An adapter raises `SourceUnavailable` with a message that starts with its `name`, and chains the upstream error: `raise SourceUnavailable("maricopa: read timed out") from error`. The message never includes request parameters.
```

- [x] **P28.** (check before [s-8fc4a3] leg a) In `docs/interface-spec.md`, under
      "## HTTP API", in the 422 row (`:1040`), change "a limit over its maximum" to
      "a limit under 1 or over its maximum". (D27)
  - expect: one row changes. No test reads it.
  - result: done. The row is `:1043` now, three lines down after P27, and the three
    words are its only change.

- [x] **P29.** (check before [s-973fce] leg a) In `docs/interface-spec.md`, under
      "## Verdicts", append the P29 sentence to the bullet that starts "A layer never
      raises on upstream failure" (`:428`), after "no module path and no message." (D30)
  - added when compiled: the decision said "an unavailable answer's caveat is the
    exception's message". This holds it to `SourceUnavailable`, whose message P27 keeps
    free of request parameters.
  - expect: the bullet gains one sentence. `tests/contract/test_answer.py` still passes:
    the model checks that a caveat exists, not what it says.
  - result: appended, and the bullet is `:431` now. `tests/contract/test_answer.py`
    passes with the rest of the suite.

P29 block:

```markdown
When the error is `SourceUnavailable`, one caveat is its message, unchanged.
```

- [x] **P30.** (check before [s-973fce] leg b) In `docs/interface-spec.md`, under
      "### `comps`", step 4 (`:598`), change the drop rule. (D31)
  - today: "Drop the group when its parcels disagree on sale date or price, or when any
    of them lacks `assessor_acres`. Otherwise"
  - becomes: "Drop the group when its parcels disagree on sale date or price, when any
    of them lacks `assessor_acres`, or when its `get_by_deed` page is truncated.
    Otherwise"
  - expect: the Caveats line is unchanged. "When groups were dropped" already counts it.
  - result: done, and step 4 is `:601` now. It is the only line under "### `comps`" in
    the diff, so the Caveats line is unchanged.

- [x] **P31.** (check before [s-973fce] leg a) In `docs/design.md`, add two reasons.
      (D30, D31)
  - Under "## Why the export respects source terms", add the first P31 block as a new
    last paragraph.
  - Under "## Why comps group by deed", append the second P31 block to the paragraph
    that starts "Two limits stay visible on every answer", after "If the cap is still
    hit, the answer says so."
  - expect: one new paragraph and one new sentence. No test reads design.md.
  - result: both are in. The first block is that section's last paragraph, `:207`. The
    second is the last sentence of the "Two limits" paragraph, `:167`.

P31 blocks:

```markdown
Caveats are not contact columns. They reach the export's Flags column whatever the region's terms say, so nothing that could hold a name goes into one. An adapter's error message becomes a caveat, which is why it never carries request parameters: an owner search carries a name.
```

```markdown
A deed whose parcel list comes back cut off at the cap is dropped, because a partial list would understate its acres and overstate its price per acre.
```

- [x] **P32.** (tech debt) Append the P32 block to `docs/sprints/techdebt.md`. (D32)
  - The decision's text said "Found during [s-8df673] review". The review is of
    [s-faab97-a], so the block says that.
  - expect: `git grep --untracked -n 't-f12e55' -- ':/docs'` finds this line and no
    other.
  - result: appended as the file's last item, `techdebt.md:64`. The box in the block
    below reads `[c]`: the item is captured there, and open there.
  - [x] (flag, answered below) The expect doesn't hold as written. The search finds
    three lines, not one:
    `techdebt.md:64`, and two in this file, the expect above and the P32 block below,
    which both quote the ID. Nothing was bent to fit it. With this file left out, by
    adding `':!/docs/sprints/reviews/r-faab97-a-foundation-parcel-port.md'` to the end
    of the command, the search finds the one line in `techdebt.md`. Before the paste,
    the ID was in this file only. For the maintainer or the review agent: accept this,
    or reword the expect.
    - answer (review agent, 2026-10-12): accepted, and the expect is reworded. It was
      written before this file quoted the ID. It now reads:
      `git grep --untracked -n 't-f12e55' -- ':/docs' ':!/docs/sprints/reviews'` finds
      one line, in `techdebt.md`. Run on 2026-10-12: it finds `techdebt.md:64` and
      nothing else. Nothing to redo.

P32 block:

```markdown
- [c] [t-f12e55] Write the merge rule for point and bbox lookups across adapters. The spec's Routing paragraph says the results "are merged" but not whether `limit` applies per adapter or to the merged result, how `truncated` combines, or what happens when two adapters return the same parcel. It waits because the demo loads one adapter, so the rule has no caller. Lands before a second adapter loads in one process, likely with Option C: put the rule in the spec's Routing paragraph and test it in [s-8df673] with two fake adapters.
      (Found during the [s-faab97-a] parcel port review, 2026-10-10.)
```

- [x] **P33.** (check before [s-8df673] leg a) In
      `docs/sprints/remaining/sprint-8df673-parcel-source.md`, append the P33 lines to
      the Watch list, after the line that starts "(leg b) Skip a record whose geometry
      has zero area". (D24, D25, D26, D30, E8)
  - expect: the Watch list grows from six lines to twelve.
  - result: appended as `:32` to `:37`, the file's last six lines. The Watch list had
    six lines and has twelve.

P33 block:

```markdown
- (leg a) Raise `SourceUnavailable` with a message that starts with the adapter's `name`, chained to the upstream error: `raise SourceUnavailable("maricopa: read timed out") from error`. Never put request parameters in the message: it becomes a caveat, caveats reach the CSV's Flags column, and an owner query carries a name. Test the prefix, that `__cause__` is the upstream error, and that the message of a failed owner search doesn't contain the query (D30).
- (leg b) Adapters are plain classes that match `ParcelSource` by shape. Never subclass it: an unwritten method would run the protocol's empty body and return `None` with no error. That covers the `regrid` stub (D26).
- (leg b) One test per adapter class: every name in `typing.get_protocol_members(ParcelSource)` is in the class's own `vars()` or set in its `__init__`, and `ParcelSource` is not in its `__mro__` (D26).
- (leg b) Set `name`, `version` and `coverage` as plain class attributes or in `__init__`. `ClassVar`, `Final`, a read-only `@property` and a frozen dataclass don't satisfy the protocol under pyright (D25).
- (leg b) `Page.parcels` is a tuple. Collect parcels in a list and build each `Page` once, with `tuple(...)`. `get_by_point` keeps returning a list (D24).
- (legs b and c) In the behavior-table tests, test the boundary: exactly `limit` matches gives `limit` parcels with `truncated=False`, and `limit` + 1 matches gives `limit` parcels with `truncated=True`. `limit` is at least 1, and an adapter may assume it (D27).
```

- [x] **P34.** (check before [s-8fc4a3] leg a) In
      `docs/sprints/remaining/sprint-8fc4a3-api-export.md`, add the P34 line as the
      first line of the Watch list. (D27)
  - expect: one more Watch line, the only one marked "(leg a)".
  - result: pasted as `:26`, the first of three Watch lines. The other two are marked
    "(leg b)".

P34 block:

```markdown
- (leg a) Declare each `limit` with both bounds, as in `Query(ge=1, le=2000)` for `/portfolio` and `Query(ge=1, le=5000)` for `/parcels`. A limit under 1 is a 422, like a limit over its maximum, and the port may assume `limit` is at least 1 (D27).
```

- [x] **P35.** (check before [s-973fce] leg a) In
      `docs/sprints/remaining/sprint-973fce-parcel-layers.md`, add the P35 lines as the
      first two lines of the Watch list. (D30, D31)
  - expect: two more Watch lines.
  - result: pasted as `:24` and `:25`. The Watch list had one line and has three.

P35 block:

```markdown
- (legs a and b) When `ctx.parcels` raises `SourceUnavailable`, the `unavailable` answer carries the exception's message as a caveat, unchanged, and `method` is `request failed: SourceUnavailable`. Test it with a fake source that raises (D30).
- (leg b) Drop a deed group whose `get_by_deed` page comes back truncated, and count it in the "groups were dropped" caveat. A partial page undercounts the deed's acres and overstates its price per acre. Test it with a fake source that returns `truncated=True` for one deed (D31).
```

- [x] **P36.** (check before the seal) In
      `docs/sprints/remaining/sprint-faab97-foundation.md`, add the P36 block to leg a,
      after the Follow-up block dated 2026-10-08 and before "## leg b". (D24–D32)
  - expect: leg a has four Follow-up blocks. The new one has five open boxes. TURN 6
    ticks them.
  - result: pasted as `:101` to `:106`, with one blank line above and below. Leg a has
    four Follow-up blocks, and the new one has five open boxes. The boxes in the block
    below read `[c]`: they are captured in the sprint file, where C20 ticks them.

P36 block:

```markdown
**Follow-up** (2026-10-10, from the parcel port review; D24, D27, D30 and D31 are in the spec)
- [c] D24: Type `Page.parcels` as `tuple[Parcel, ...]`.
- [c] D28: Read the port's signatures, attributes, `Page` and `BBox` from the spec's code block in `tests/parcels/test_base.py`, and delete the hand-typed table.
- [c] D29: Hold the Situation table in `base.py`'s docstring to the spec's, with a test.
- [c] D26, D27: Say in `base.py`'s docstring that `limit` is at least 1 and that adapters never subclass `ParcelSource`.
- [c] Close the test gaps the review's mutation runs found, and give `base.py` an `__all__`: F45 to F50 in `docs/sprints/reviews/r-faab97-a-foundation-parcel-port.md`.
```

### TURN 2: test gaps, tests only

No source file changes in this turn. Every test here passes on today's code. All of it is
in `tests/parcels/test_base.py`.

- [x] **F45.** (check before the seal) Replace
      `test_the_protocol_has_exactly_the_six_methods` (`:47`) with
      `test_the_protocol_has_exactly_its_nine_members`. (E15; M1, M5, M6)
  - Add a module constant under `SPEC`:
    `ATTRIBUTES = {"name": str, "version": str, "coverage": frozenset[str]}`.
  - The test asserts `typing.is_protocol(ParcelSource)`, and
    `typing.get_protocol_members(ParcelSource) == set(SPEC) | set(ATTRIBUTES)`.
  - Why: the old test collected coroutine functions from `vars()`, so a seventh method
    that isn't `async` passed, and so did a class that is no longer a `Protocol`.
  - expect: passes today.
  - result: replaced, and it passes. It fails, alone in the file, with a seventh method
    that isn't `async` added to the protocol, and with `Protocol` taken off the class.

- [x] **F46.** (check before the seal) In `test_method_signatures_match_the_spec`
      (`:36`), read the method from the class's own namespace and add three asserts.
      In `test_the_protocol_attributes` (`:56`), compare with `ATTRIBUTES` and add one.
      (E15; M2, M3, M13)
  - `function = vars(ParcelSource)[method]`, then `assert inspect.isfunction(function)`.
    A `staticmethod` or `classmethod` is not a function there. The old six-methods test
    caught that by accident, and F45 removes it.
  - Every parameter's `kind` is `inspect.Parameter.POSITIONAL_OR_KEYWORD`.
  - No parameter has a default: `[p.name for p in ... if p.default is not p.empty] == []`.
  - In the attributes test: `[name for name in ATTRIBUTES if name in vars(ParcelSource)] == []`.
    An attribute given a value shows up in `vars()`.
  - expect: passes today. The signature test still gives six results.
  - result: done, and all of it passes. The signature test gives six results. One
    method's case fails, alone, for each of these: `get_by_point` made a `staticmethod`
    or a `classmethod`, and on `get_by_bbox`, `limit` made keyword-only, `bbox` made
    positional-only, or `limit` given a default. `test_the_protocol_attributes` fails,
    alone, when `name` is given a value.

- [x] **F47.** (check before the seal) In `test_page_fields` (`:70`), add an assert
      that no field has a default or a default factory. Add `test_pages_compare_by_value`:
      two pages with equal fields are `==`, and two that differ in `truncated` are `!=`.
      (E19; M4, M11)
  - expect: passes today. One new test.
  - result: done, with one new test, and both pass. `test_page_fields` fails, alone,
    with a default on `truncated`. `test_pages_compare_by_value` fails, alone, with
    `eq=False` on the dataclass.

- [x] **F48.** (check before the seal) Rename `test_source_unavailable_is_an_exception`
      (`:77`) to `test_source_unavailable_is_a_plain_exception`, and assert
      `SourceUnavailable.__bases__ == (Exception,)`. (M7)
  - Why: under `TimeoutError` or `OSError`, an `except` written for something else
    would swallow it.
  - expect: passes today.
  - result: renamed, and it passes. The new assert sits under the old `issubclass` one,
    which the item didn't say to remove. F51's block drops it at TURN 4. The test
    fails, alone, with the class under `TimeoutError` and under `OSError`.

- expect at the end of TURN 2: `492 passed`.
  - result: `492 passed`, 13 of them in this file. No source file changed.
  - How the "fails, alone" lines above were measured: each change was made to a copy of
    `base.py`'s text held in memory and loaded in place of the module for one run of
    `tests/parcels`. Twelve changes, each failing one test with the other twelve
    passing, and the unchanged copy gives 13 passed. Nothing was written to disk. They
    are the coding agent's own checks, not the `e-` file's M runs, which are C19's.

### TURN 3: D24 and `__all__`

- [x] **F49.** (check before the seal) `Page.parcels` becomes a tuple. (D24, E7)
  - `src/onebigmap/parcels/base.py:23`: `parcels: tuple[Parcel, ...]`.
  - `tests/parcels/test_base.py`: `test_page_fields` expects
    `("parcels", tuple[Parcel, ...])`, and every `Page(parcels=[], ...)` in the file
    becomes `Page(parcels=(), ...)`.
  - expect on the way, with `base.py` changed and the tests not: 1 failed,
    `test_page_fields`, and 491 passed.
  - expect: `492 passed`.
  - result: done. On the way, with `base.py` changed and the tests not, the suite read
    `1 failed, 491 passed`, and the failure was `test_page_fields`. With the tests
    changed it reads `492 passed`. Five `Page(parcels=[], ...)` became
    `Page(parcels=(), ...)`, in two tests. `test_page_fields` fails, alone, with
    `parcels` put back to `list[Parcel]`, and with `tuple[Parcel]`.

- [x] **F50.** (check before leg b) Give `base.py` an `__all__`, under the imports:
      `__all__ = ["BBox", "Page", "ParcelSource", "SourceUnavailable"]`. Add
      `test_the_module_exports`, which asserts exactly that list. The test file imports
      the module for it: `from onebigmap.parcels import base`. (N2)
  - expect: `493 passed`.
  - result: done, and the suite reads `493 passed`, 14 of them in this file.
    `from onebigmap.parcels.base import *` binds those four names and no others.
    `test_the_module_exports` fails, alone, with a name dropped from `__all__`, a name
    added, two names swapped, the list made a tuple, and `__all__` deleted.
  - The "fails, alone" lines in this turn were measured as TURN 2's were, on a copy of
    `base.py` in memory, with nothing written to disk. TURN 2's twelve changes still
    each fail their one test on these files.

### TURN 4: D28, the tests read the spec

- [x] **F51.** (check before the seal) Replace `tests/parcels/test_base.py` with the F51
      block. (D28, E16; M16, M17)
  - What changes: the hand-typed `SPEC` table and `ATTRIBUTES` go. Three helpers read
    the code block under "## Parcel source port" and evaluate each annotation in
    `base.py`'s namespace, so types are compared as objects. Every test that used the
    table now uses the parsed block. One test is new:
    `test_the_spec_block_names_what_base_exports`.
  - added when compiled: the decision named the six methods. The block also supplies
    the three attributes, `Page`'s fields, `BBox` and `SourceUnavailable`'s base.
  - The names, the asserts and the helpers' behavior are what was measured. Comment
    wording is yours.
  - `SPEC` is now the path to the spec, as in `tests/contract/test_spec_tables.py`.
  - expect: `494 passed`, 15 of them in this file.
  - expect, as a check that the tests now read the spec: change `deed_id` to
    `deed_number` on the spec's `get_by_deed` line, run the suite, and see 1 failed,
    `test_method_signatures_match_the_spec[get_by_deed]`. Undo the change.
  - result: replaced. The file is the F51 block byte for byte, comments and docstring
    included. A script wrote it from the block below, so nothing was retyped. The suite
    reads `494 passed`, 15 of them in this file.
  - result of the check: with `deed_id` changed to `deed_number` on the spec's
    `get_by_deed` line, the suite read `1 failed, 493 passed`, and the failure was
    `test_method_signatures_match_the_spec[get_by_deed]`. The change is undone, and
    `git diff` shows nothing for the spec.
  - Also measured, in memory as at TURNs 2 and 3, with nothing written to disk:
    19 changes to `base.py` each fail at least one test. 16 changes to the spec's block
    each fail at least one: a parameter renamed, retyped or made keyword-only, two
    swapped, a return type, `async` dropped, a method added or removed, an attribute
    added, retyped or moved, a `Page` field retyped (two ways), `BBox`,
    `SourceUnavailable`'s base, and a fifth top-level name.
  - [x] (flag, answered below) Five changes to the spec's block pass all 15 tests
    while `base.py` stays as it
    is. D28 was decided so that a changed spec fails.
    1. a default on a parameter: `limit: int = 2000` on `get_by_bbox`
    2. `**options: str` added to `get_by_bbox`
    3. `Page`'s two fields swapped
    4. `@dataclass(frozen=True)` above `Page` changed to `@dataclass`
    5. `class ParcelSource(Protocol):` changed to `class ParcelSource:`

    The tests hold `base.py` to each of these by a value written in the test, and never
    read the spec's side of it. So the module docstring's "a signature changed on one
    side and not the other fails here" is not true of 1 and 2. No assert was added:
    the block's asserts are what was measured, and adding one reads as a choice
    (rule 7). Measured in memory: four more asserts, five lines, fail on all five and
    pass on the files as they are. One goes in the signature test, that `spec.args` has
    no positional-only, keyword-only or variadic parameter and no default. The other
    three read the order of the block's `Page` fields, its decorator, and
    `ParcelSource`'s bases. For the maintainer or the review agent: accept the five,
    or say which to close.
    - answer (review agent, 2026-10-12): close all five. D28 was decided so that a
      changed spec fails, and these five are changes to the spec. The fix is F54, in
      TURN 5b. Run it before TURN 6. It follows from D28, so nothing goes back to the
      maintainer to decide.
  - Smaller, for the docstring turn: the docstring says "these tests fail on the
    parse". What happens is an error while pytest collects this file, and then no test
    runs at all. With the heading renamed in the spec, the whole suite ends `1 error`,
    exit code 2, "Interrupted: 1 error during collection", and none of the 494 runs.
    The docstring is as the block has it.
    - answer (review agent, 2026-10-12): correct, and confirmed: with the heading
      renamed, the suite ends `1 error`, "Interrupted: 1 error during collection". The
      sentence is the test file's, not `base.py`'s, so rule 10 doesn't cover it. F54
      rewords it.

F51 block (fenced with four backticks, because the code holds three):

````python
"""The parcel port against the code block in docs/interface-spec.md.

The tests read the block under "## Parcel source port" and compare `base.py` with it,
so a signature changed on one side and not the other fails here. Annotations are
evaluated in `base.py`'s own namespace and compared as types, not as text.

If the block's layout changes, these tests fail on the parse. Fix the parser to match
the spec, never the other way round.
"""

import ast
import dataclasses
import inspect
import typing
from pathlib import Path

import pytest

from onebigmap.parcels import base
from onebigmap.parcels.base import BBox, Page, ParcelSource, SourceUnavailable

SPEC = Path(__file__).parents[2] / "docs" / "interface-spec.md"
HEADING = "## Parcel source port"


def spec_section() -> str:
    """The spec's text from `HEADING` to the next `## ` heading."""
    text = SPEC.read_text(encoding="utf-8")
    section = text[text.index(f"\n{HEADING}\n") + 1 :]
    return section[: section.index("\n## ")]


def spec_block() -> dict[str, ast.stmt]:
    """The first `python` block in the section, as top-level name → its statement."""
    section = spec_section()
    block = section[section.index("```python\n") + len("```python\n") :]
    named = {}
    for node in ast.parse(block[: block.index("\n```")]).body:
        name = node.targets[0].id if isinstance(node, ast.Assign) else node.name
        named[name] = node
    return named


def evaluated(node: ast.expr) -> object:
    """An annotation from the spec, as the type it names inside `base.py`."""
    return eval(ast.unparse(node), vars(base))


def annotated(cls: ast.ClassDef) -> dict[str, object]:
    """A class's annotated names → their types, in the order the spec lists them."""
    return {
        node.target.id: evaluated(node.annotation)
        for node in cls.body
        if isinstance(node, ast.AnnAssign)
    }


BLOCK = spec_block()
METHODS = {
    node.name: node
    for node in BLOCK["ParcelSource"].body
    if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
}
ATTRIBUTES = annotated(BLOCK["ParcelSource"])


def test_the_spec_block_names_what_base_exports():
    assert list(BLOCK) == ["BBox", "Page", "SourceUnavailable", "ParcelSource"]
    assert sorted(BLOCK) == base.__all__


def test_bbox_matches_the_spec():
    assert BBox == evaluated(BLOCK["BBox"].value) == tuple[float, float, float, float]


@pytest.mark.parametrize("method", list(METHODS))
def test_method_signatures_match_the_spec(method):
    spec = METHODS[method]
    function = vars(ParcelSource)[method]
    # A plain method: a staticmethod or classmethod here would not be a function.
    assert inspect.isfunction(function)
    assert inspect.iscoroutinefunction(function) == isinstance(spec, ast.AsyncFunctionDef)
    signature = inspect.signature(function).parameters
    assert list(signature) == [arg.arg for arg in spec.args.args]
    # Every argument may be passed by position or by name, and none is optional.
    assert {p.kind for p in signature.values()} == {inspect.Parameter.POSITIONAL_OR_KEYWORD}
    assert [p.name for p in signature.values() if p.default is not p.empty] == []
    expected = {arg.arg: evaluated(arg.annotation) for arg in spec.args.args[1:]}
    expected["return"] = evaluated(spec.returns)
    assert typing.get_type_hints(function) == expected


def test_the_protocol_has_exactly_the_specs_members():
    # get_protocol_members sees a method that isn't async, which a walk over
    # coroutine functions would miss.
    assert len(METHODS) == 6
    assert typing.is_protocol(ParcelSource)
    assert typing.get_protocol_members(ParcelSource) == set(METHODS) | set(ATTRIBUTES)


def test_the_protocol_attributes():
    assert typing.get_type_hints(ParcelSource) == ATTRIBUTES
    assert list(ATTRIBUTES) == ["name", "version", "coverage"]
    # Declared, never given a value: a default here would be inherited by nothing,
    # since adapters don't subclass the protocol.
    assert [name for name in ATTRIBUTES if name in vars(ParcelSource)] == []


def test_page_is_frozen():
    page = Page(parcels=(), truncated=False)
    with pytest.raises(dataclasses.FrozenInstanceError):
        page.truncated = True


def test_page_fields():
    fields = dataclasses.fields(Page)
    assert {f.name: f.type for f in fields} == annotated(BLOCK["Page"])
    assert [f.name for f in fields] == ["parcels", "truncated"]
    missing = dataclasses.MISSING
    assert [f.name for f in fields if (f.default, f.default_factory) != (missing, missing)] == []


def test_pages_compare_by_value():
    assert Page(parcels=(), truncated=True) == Page(parcels=(), truncated=True)
    assert Page(parcels=(), truncated=True) != Page(parcels=(), truncated=False)


def test_source_unavailable_is_a_plain_exception():
    # Directly under Exception, so an `except TimeoutError` or `except OSError`
    # written for something else never swallows it.
    assert SourceUnavailable.__bases__ == (Exception,)
    assert ast.unparse(BLOCK["SourceUnavailable"].bases[0]) == "Exception"


def test_the_module_exports():
    assert base.__all__ == ["BBox", "Page", "ParcelSource", "SourceUnavailable"]
````

### TURN 5: D29, the docstring's table

- [x] **F52.** (check before the seal) Add
      `test_the_docstring_carries_the_specs_situation_table` to
      `tests/parcels/test_base.py`. (D29, N5; M8, M9, M17)
  - expect: `495 passed`, before F53 and after it. The docstring's table already equals
    the spec's.
  - result: added as the file's last test, the F52 block as written. The suite read
    `495 passed` before F53 and reads `495 passed` after it, 16 of them in this file.
  - Measured in memory, with nothing written to disk: the test fails, alone, for five
    changes to the docstring's table (a row deleted, reworded or added, two swapped,
    the whole table gone) and for five to the spec's (a row reworded, added or removed,
    the header renamed, the blank line under the table removed).

F52 block:

```python
def test_the_docstring_carries_the_specs_situation_table():
    section = spec_section()
    table = section[section.index("| Situation |") :].split("\n\n")[0].splitlines()
    assert len(table) == 6
    assert [line for line in base.__doc__.splitlines() if line.startswith("|")] == table
```

- [x] **F53.** (check before [s-8df673] leg b) In `src/onebigmap/parcels/base.py`, add
      the F53 block to the module docstring, after the table's last row (`:8`) and
      before the closing quotes, with one blank line above it. (D26, D27)
  - Nothing else in the docstrings changes in this checklist (rule 10).
  - expect: `495 passed`. `uv run pytest tests/parcels --cov=onebigmap.parcels` reports
    `base.py` at 15 statements, 100%.
  - result: added as written, `:10` to `:13`, and nothing else in the docstrings
    changed. `495 passed`. Coverage, from
    `uv run --locked pytest tests/parcels --cov=onebigmap.parcels`: `base.py` at 15
    statements, none missed, 100%.
  - Deleting either of the two paragraphs passes every test, and so does changing the
    spec's `limit` bullet. That is "not pinned, on purpose", below. Measured in memory.

F53 block:

```text
`limit` is at least 1. Callers guarantee it, and adapters may assume it.

Adapters are plain classes that match `ParcelSource` by shape. Never subclass it: an
unwritten method would run the protocol's empty body and return `None`.
```

### TURN 5b: the spec's side of the class lines and argument lists

Added 2026-10-12 by the review agent, to answer the flag under F51. It follows from D28
and holds no new decision.

- [x] **F54.** (check before the seal) Apply the F54 patch to
      `tests/parcels/test_base.py`. (D28)
  - Why: the tests held `base.py` to five things by a value written in the test, and
    never read the spec's side. So a default, a `**options`, swapped `Page` fields, a
    dropped `frozen=True` or a dropped `Protocol` in the spec's block passed.
  - The patch makes four changes. Nothing else in the file moves:
    1. `test_the_spec_block_names_what_base_exports` gets two asserts. One reads each
       class's decorators and bases from the block. One says no field or attribute in
       the block is given a value.
    2. `test_method_signatures_match_the_spec` gets two asserts on the spec's side: the
       argument list is plain arguments only, and the method has no decorator.
    3. `test_page_fields` compares the field order with the block's order too.
    4. The module docstring's last paragraph says what happens when the parse fails:
       pytest stops at collection.
  - how: save the block as a file and run `git apply <file>`, or make the four edits by
    hand. `git apply --check` passed against `5f0e7ba`.
  - Comment wording is yours. The asserts are what was measured.
  - expect: `495 passed`, 16 of them under `tests/parcels`. No new test function.
  - expect, as a check: in the spec's block, change `get_by_bbox`'s `limit: int` to
    `limit: int = 2000`, run `uv run --locked pytest -q tests/parcels`, and see
    `1 failed, 15 passed`, the failure being
    `test_method_signatures_match_the_spec[get_by_bbox]`. Undo the change.
  - Measured in a scratch copy at `5f0e7ba`, one change at a time to the spec's block,
    `base.py` left as it is. Each fails exactly one test: your five; `*more: str`, a
    keyword-only and a positional-only argument; `@dataclass(frozen=True)` removed
    whole; `@runtime_checkable` added; a second base on `SourceUnavailable`; a base on
    `Page`; `truncated: bool = False`; `name: str = "x"`; `@staticmethod` on a method.
    Five changes to `base.py` alone still fail, and the unchanged files pass.
  - Not pinned, on purpose: the comments in the spec's block.
  - result: applied with `git apply`, which read the patch from the block below, so
    nothing was retyped and no file was saved. It applied cleanly at `37c07de`, with
    the comments as the patch has them. The suite reads `495 passed`, 16 of them under
    `tests/parcels`, and the file has the same 11 test functions as before.
  - result of the check: with `limit: int = 2000` on the spec's `get_by_bbox` line,
    `uv run --locked pytest -q tests/parcels` read `1 failed, 15 passed`, and the
    failure was `test_method_signatures_match_the_spec[get_by_bbox]`. The change is
    undone, and `git diff` shows nothing for the spec.
  - Also measured, in memory as before, with nothing written to disk. The five from
    TURN 4 each fail exactly one test now. The other 21 changes to the spec's block
    from TURNs 4 and 5 still fail at least one, and so do 22 changes to `base.py`.
  - [x] (flag, answered below) Two changes to the spec's block still pass all 16,
    with `base.py` as it is:
    1. a bare assignment in a class body: `timeout = 30` above `name` in `ParcelSource`
    2. a method added to `Page`: `def is_empty(self) -> bool: ...`

    Neither is a field, an attribute or a method of the protocol, and those are all the
    tests read from a class body. A changed comment passes too, as "Not pinned, on
    purpose" says. Both are unlikely edits. They are here because F54's answer holds
    the tests to "a changed spec fails". No assert was added. Measured in memory: one
    more assert in `test_the_spec_block_names_what_base_exports`, on the kind of each
    statement in each class body, fails on both and passes on the files as they are.
    The kinds today are two `AnnAssign` in `Page`, one `Expr` in `SourceUnavailable`,
    and three `AnnAssign` then six `AsyncFunctionDef` in `ParcelSource`. For the
    maintainer or the review agent: accept the two, add them to "Not pinned", or close
    them.
    - answer (review agent, 2026-10-15): close both. Neither is cosmetic. `timeout = 30`
      in a protocol's body is a member with a value, so every adapter would need it.
      A method on `Page` is a new thing callers can call. The fix is F55, in TURN 5c,
      the one assert you measured, with one change: `...`, `pass` and a docstring are
      left out of the comparison, so the spec can write a stub body either way.

F54 patch:

```diff
--- a/tests/parcels/test_base.py
+++ b/tests/parcels/test_base.py
@@ -4,8 +4,8 @@ The tests read the block under "## Parcel source port" and compare `base.py` wit
 so a signature changed on one side and not the other fails here. Annotations are
 evaluated in `base.py`'s own namespace and compared as types, not as text.
 
-If the block's layout changes, these tests fail on the parse. Fix the parser to match
-the spec, never the other way round.
+If the block's layout changes, this file errors while pytest collects it, and pytest
+then runs no test at all. Fix the parser to match the spec, never the other way round.
 """
 
 import ast
@@ -67,6 +67,23 @@ ATTRIBUTES = annotated(BLOCK["ParcelSource"])
 def test_the_spec_block_names_what_base_exports():
     assert list(BLOCK) == ["BBox", "Page", "SourceUnavailable", "ParcelSource"]
     assert sorted(BLOCK) == base.__all__
+    # What the spec writes on and above each class line.
+    classes = {name: node for name, node in BLOCK.items() if isinstance(node, ast.ClassDef)}
+    assert {
+        name: ([ast.unparse(d) for d in node.decorator_list], [ast.unparse(b) for b in node.bases])
+        for name, node in classes.items()
+    } == {
+        "Page": (["dataclass(frozen=True)"], []),
+        "SourceUnavailable": ([], ["Exception"]),
+        "ParcelSource": ([], ["Protocol"]),
+    }
+    # The block declares fields and attributes. It never gives one a value.
+    assert [
+        ast.unparse(node)
+        for cls in classes.values()
+        for node in cls.body
+        if isinstance(node, ast.AnnAssign) and node.value
+    ] == []
 
 
 def test_bbox_matches_the_spec():
@@ -76,6 +93,9 @@ def test_bbox_matches_the_spec():
 @pytest.mark.parametrize("method", list(METHODS))
 def test_method_signatures_match_the_spec(method):
     spec = METHODS[method]
+    # The spec's side: plain arguments only, no default, no decorator.
+    assert ast.unparse(spec.args) == ", ".join(ast.unparse(arg) for arg in spec.args.args)
+    assert spec.decorator_list == []
     function = vars(ParcelSource)[method]
     # A plain method: a staticmethod or classmethod here would not be a function.
     assert inspect.isfunction(function)
@@ -115,7 +135,7 @@ def test_page_is_frozen():
 def test_page_fields():
     fields = dataclasses.fields(Page)
     assert {f.name: f.type for f in fields} == annotated(BLOCK["Page"])
-    assert [f.name for f in fields] == ["parcels", "truncated"]
+    assert [f.name for f in fields] == list(annotated(BLOCK["Page"])) == ["parcels", "truncated"]
     missing = dataclasses.MISSING
     assert [f.name for f in fields if (f.default, f.default_factory) != (missing, missing)] == []
 
```

### TURN 5c: what else a class body in the spec holds

Added 2026-10-15 by the review agent, to answer the flag under F54. It follows from D28
and holds no new decision.

- [x] **F55.** (check before the seal) Apply the F55 patch to
      `tests/parcels/test_base.py`. (D28)
  - Why: the tests read only fields, attributes and protocol methods from a class body.
    A plain assignment, or a method on `Page`, in the spec's block passed.
  - The patch adds one assert to `test_the_spec_block_names_what_base_exports`, after
    the one on values. Nothing else in the file moves.
  - how: as F54, `git apply`. `git apply --check` passed against `d73a3fe`.
  - Comment wording is yours. The assert is what was measured.
  - expect: `495 passed`, 16 of them under `tests/parcels`. No new test function.
  - expect, as a check: in the spec's block, add `    timeout = 30` above `name: str` in
    `ParcelSource`, run `uv run --locked pytest -q tests/parcels`, and see
    `1 failed, 15 passed`, the failure being
    `test_the_spec_block_names_what_base_exports`. Undo the change.
  - Measured in a scratch copy at `d73a3fe`, one change at a time to the spec's block,
    `base.py` left as it is: your two each fail exactly one test, and so do all of
    F54's fifteen. Five changes to `base.py` alone still fail, and the unchanged files
    pass.
  - Not pinned, on purpose: the comments in the spec's block, and how a stub body is
    written. `pass` in place of `...` passes, and so does a docstring in a class body.
  - result: applied with `git apply`, which read the patch from the block below, so
    nothing was retyped and no file was saved. It applied cleanly at `6b4054d`, with
    the comment as the patch has it. The suite reads `495 passed`, 16 of them under
    `tests/parcels`, and the file has the same 11 test functions as before.
  - result of the check: with `    timeout = 30` above `name: str` in the spec's
    `ParcelSource`, `uv run --locked pytest -q tests/parcels` read
    `1 failed, 15 passed`, and the failure was
    `test_the_spec_block_names_what_base_exports`. The change is undone, and
    `git diff` shows nothing for the spec.
  - Also measured, in memory, one change at a time to the spec's block, `base.py` as it
    is, with nothing written to disk. The unchanged files pass. Each of these fails
    exactly one test, the same one: `def is_empty` on `Page`, the second change from
    the TURN 5b flag; `__slots__ = ()`, a property and an `async def` on `Page`; a
    field on `SourceUnavailable`; a nested class in `ParcelSource`; and `coverage`
    moved below the methods. The forms under "Not pinned" pass: `pass` for `...`, and
    a docstring for `...` or at the top of `Page` or `ParcelSource`.
  - [x] (flag, answered below) One change to the spec's block still passes all 16,
    with `base.py` as it is:
    `(timeout := 30)` above `name` in `ParcelSource`. An assignment expression written
    as a statement makes a member with a value, as `timeout = 30` does, but it parses
    as an `ast.Expr`, and `filler` skips every `ast.Expr`. An unlikely edit, like the
    two before it. Nothing was changed, since the assert is what was measured.
    Measured in memory: a narrower filler, `pass` or an `ast.Expr` whose value is an
    `ast.Constant`, fails on it. It gives the same answer as F55's on the unchanged
    files, the two changes from the TURN 5b flag and the four "Not pinned" forms. For
    the maintainer or the review agent: accept it, add it to "Not pinned", or close
    it.
    - answer (review agent, 2026-10-15): close it, with the narrower filler you
      measured. F55's comment says it skips `...`, `pass` and a docstring, and skipping
      every `ast.Expr` is wider than that comment. The gap is wider than the walrus,
      too: a bare call such as `register()` in a class body also passes today. The fix
      is F56, in TURN 5d.

F55 patch:

```diff
--- a/tests/parcels/test_base.py
+++ b/tests/parcels/test_base.py
@@ -84,6 +84,17 @@ def test_the_spec_block_names_what_base_exports():
         for node in cls.body
         if isinstance(node, ast.AnnAssign) and node.value
     ] == []
+    # Nothing else in a class body: no plain assignment, no method on `Page`. A body of
+    # `...`, `pass` or a docstring says nothing, so it isn't read.
+    filler = ast.Expr | ast.Pass
+    assert {
+        name: [type(node).__name__ for node in cls.body if not isinstance(node, filler)]
+        for name, cls in classes.items()
+    } == {
+        "Page": ["AnnAssign"] * 2,
+        "SourceUnavailable": [],
+        "ParcelSource": ["AnnAssign"] * 3 + ["AsyncFunctionDef"] * 6,
+    }
 
 
 def test_bbox_matches_the_spec():
```

### TURN 5d: only a stub body is skipped

Added 2026-10-15 by the review agent, to answer the flag under F55. It follows from D28
and holds no new decision. Per the updated rules, this item describes the fix and does
not write it.

- [x] **F56.** (check before the seal) In `tests/parcels/test_base.py`, narrow F55's
      `filler` to what its comment says it skips. (D28)
  - Why: `filler` skips every `ast.Expr`, so any expression written as a statement in a
    class body passes. Two examples: `(timeout := 30)`, which makes a member with a
    value as `timeout = 30` does, and a bare call like `register()`.
  - What must hold: a statement in a class body is skipped only when it is `pass`, or an
    expression statement whose value is a constant. That covers `...` and a docstring.
    Every other statement is compared, as now.
  - Nothing else in the file moves. Update F55's comment if your wording no longer
    matches.
  - expect: `495 passed`, 16 of them under `tests/parcels`. No new test function.
  - expect, as a check: in the spec's block, add `    (timeout := 30)` above
    `name: str` in `ParcelSource`, run `uv run --locked pytest -q tests/parcels`, and
    see `1 failed, 15 passed`, the failure being
    `test_the_spec_block_names_what_base_exports`. Undo the change. Do the same with
    `    register()` in its place: the same result.
  - expect, as a check that the stub forms still pass: `pass` in place of `...` on
    `SourceUnavailable`, and a docstring as the first line of `Page` and of
    `ParcelSource`, each read `16 passed`. Undo each.
  - Measured in a scratch copy at `1d0a04f`, one change at a time to the spec's block,
    `base.py` as it is: all of the above held, and `timeout = 30` still fails.
  - Not pinned, on purpose: unchanged from F55. The comments in the spec's block, and
    how a stub body is written.
  - result: `filler` is now a function inside the test: `pass`, or an `ast.Expr` whose
    value is an `ast.Constant`. The assert calls it. A union of types can't say "an
    `ast.Expr` whose value is a constant", so it had to be a function. No other test
    in the repo defines one inside itself. A blank line sets it off on each side.
    F55's comment stays as written, since it names what the function skips. The suite
    reads `495 passed`, 16 of them under `tests/parcels`, and the file has the same 11
    test functions as before.
  - result of the checks: each change was made to the spec in place, then
    `uv run --locked pytest -q tests/parcels` was run, and the spec was written back.
    `(timeout := 30)` and `register()` above `name: str` each read
    `1 failed, 15 passed`, the failure being
    `test_the_spec_block_names_what_base_exports`. `pass` in place of `...` on
    `SourceUnavailable`, and a docstring as the first line of `Page` and of
    `ParcelSource`, each read `16 passed`. Run the same way, `timeout = 30` still reads
    `1 failed, 15 passed`, with the same failure. `git diff` shows nothing for the
    spec.

### TURN 6: closing checks

- [x] **C16.** Run `uv run --locked pytest -q`.
  - expect: `495 passed`.
  - result: `495 passed`.

- [x] **C17.** Search for what should be gone:
      `git grep --untracked -nE 'parcels=\[\]|parcels: list\[Parcel\]|"get_by_id": \(' -- ':/src' ':/tests/parcels' ':/docs/interface-spec.md'`
  - expect: no hits. `get_by_point`'s `-> list[Parcel]` doesn't match, and stays.
  - result: no hits, with the pathspec as narrowed. As a check that the pattern can
    match, the same search on the tree at `954362b`, after TURN 2, finds five lines in
    the two parcel files.
  - [x] (flag, answered below) Found at TURN 3, before this item is run: the expect
    can't hold as written.
    `parcels=\[\]` also matches `tests/contract/test_dossier.py:261`,
    `dossier_json.update(parcels=[], answers=[])`. That is a Dossier test, it has
    nothing to do with `Page`, and no item here changes it. The search was run at the
    start of TURN 3 as a check that the pattern matches at all: it found that line and
    five in the two parcel files. At TURN 6 it will find that one line. With `':/tests'`
    narrowed to `':/tests/parcels'` it should find none. For the maintainer or the
    review agent, before TURN 6: reword the expect, or narrow the pathspec.
    - answer (review agent, 2026-10-12): the pathspec is narrowed. `':/tests'` is now
      `':/tests/parcels'` in the command above. `test_dossier.py:261` builds a
      Dossier's JSON and stays as it is. Run on 2026-10-12 at `5f0e7ba`: no hits.

- [x] **C18.** Search for the two spec edits the routes and layers depend on:
      `git grep --untracked -nE 'limit under 1|page is truncated|one caveat is its message' -- ':/docs/interface-spec.md'`
  - expect: three hits, one per phrase.
  - result: three hits, one per phrase: `:1043` for "limit under 1", `:601` for "page
    is truncated", and `:431` for "one caveat is its message".

- [x] **C19.** (review agent) Re-run the `e-` file's mutation runs against the finished
      files, in a scratch copy.
  - expect: M1 to M9, M11, M13, M16 and M17 each fail at least one test. M10
    (`@runtime_checkable` added) and M14 (the `BBox` comment) still pass, by design. The
    seventeen controls still fail. Measured on the scratch copy of this change set: all
    of that held.
  - added 2026-10-12: also re-run F54's fifteen changes to the spec's block.
  - added 2026-10-15: and F55's two, and F56's walrus and bare call.
  - result (review agent, 2026-10-15): all of it held, at `e237f5e`, on a scratch copy.
    Each change was applied alone and the whole suite run. The unchanged files read
    `495 passed`, before and after.
    - The thirteen that were missed at review time each fail exactly one test, all in
      `tests/parcels/test_base.py`. M8, M9 and M17 fail the docstring-table test. M16
      fails the signature test.
    - M10 and M14 pass, by design.
    - The seventeen controls fail one or two tests each. c14 fails
      `tests/contract/test_loading.py`, as before. M15 is now the reverse change,
      `parcels` back to a list, and fails `test_page_fields`.
    - F54's fifteen, F55's two and F56's two changes to the spec's block each fail
      exactly one test, with `base.py` as it is.
    - The three stub forms F56 leaves unpinned pass: `pass` for `...`, and a docstring
      as the first line of `Page` and of `ParcelSource`.
    - Of the `e-` file's 32 changes, 30 are now caught and 2 pass by design. At review
      time, 17 were caught.

- [x] **C20.** Tick the five boxes P36 added to leg a's Follow-up in
      `docs/sprints/remaining/sprint-faab97-foundation.md`.
  - expect: no open box in that block.
  - result: all five are ticked, each checked at the code first, and no open box is
    left in that block.
    - D24: `base.py:30` reads `parcels: tuple[Parcel, ...]`.
    - D28: the test file builds `METHODS`, `ATTRIBUTES`, `Page`'s fields and `BBox`
      from the parsed block, and the hand-typed table is gone (C17).
    - D29: `test_the_docstring_carries_the_specs_situation_table` passes.
    - D26, D27: `base.py:10` to `:13` hold the two rules.
    - The test gaps: F45 to F50 are ticked above, and `base.py:22` is `__all__`.
  - Two boxes stay open elsewhere in leg a, and neither is from this review: the
    clean-clone done-when item, and the `rejects_at` follow-up for
    `tests/contract/test_parcel.py` ([h-648b9a]).

### Already tracked, and handled by design

- already tracked: [h-f7478e]. Pyright's first run reports `test_base.py:67`, the
  assignment to a frozen field that the test is about (N4). The parsed-spec tests add to
  that backlog: `ast` nodes are loosely typed, and `base.__doc__` is `str | None`.
- already tracked: [s-8df673] legs b and c. The port's behavior table gets tests there,
  per method (E18). P33 adds the boundary case.
- already tracked: [t-06dd86]. Frozen stops assignment only. D24 closes it for `Page`.
- handled by design; verify: an adapter returns empty, not an error, for a county it
  doesn't cover (E10).
  - look: `docs/interface-spec.md` → Parcel source port, the Routing paragraph; Region
    file format, the bullets under the example
  - expect: "The engine holds one adapter per county, taken from the region files", and
    "`parcel_source` names an adapter whose `coverage` includes the county".
- handled by design; verify: timeouts and retries belong to the client, not the port
  (E14).
  - look: `docs/interface-spec.md` → ArcGIS REST conventions, the bullets under the table
  - expect: "Timeouts, retries and concurrency come from app config."
- handled by design; verify: `comps` needs no flag for a source without deed ids (I2).
  - look: `docs/interface-spec.md` → `comps`, step 3
  - expect: "A parcel with no deed id is its own group."
- not in this checklist: the fuller docstrings for `base.py` (D29's second half), the
  field guide entries, and the notes for the kit (K1 to K6 in the `e-` file). The
  maintainer and the review agent take those after this checklist.
- not pinned, on purpose: F53's two sentences. No test reads them, because the docstring
  turn may move them.

## Doc Edits Checklist: follow-up (D33, D34, D35)

Added 2026-10-15. The review agent lands these before handing F57 to the coding agent.
None of them edits text a test reads.

- [x] **P37.** (check before the seal) In `README.md`, Repo structure: in the tree, the
      two `base.py` lines become `port.py`. Above the tree, add the P37 line. (D33)
  - expect: `git grep -n 'port\.py\|packaged by feature' -- README.md` finds three lines.
  - actual [three lines: `README.md:71`, the new line, and `:97` and `:101`, the tree]

P37 line:

```markdown
Ports and adapters, packaged by feature: each folder under `src/onebigmap/` is one subject, and holds its port, `port.py`, beside the modules that implement it.
```

- [x] **P38.** (check before the seal) In
      `docs/sprints/remaining/sprint-faab97-foundation.md`, leg a's done-when line that
      names `onebigmap.parcels.base` names `onebigmap.parcels.port` instead. Its box
      stays ticked: F57 makes it true again, and C21 checks it. (D33)
  - expect: `git grep -n 'onebigmap\.parcels\.' -- docs/sprints/remaining/sprint-faab97-foundation.md`
    finds one line, and it says `onebigmap.parcels.port`.
  - actual [one line, `:30`, `onebigmap.parcels.port`]

- [x] **P39.** (superseded by P42) In the same file, leg e's done-when line that names
      `onebigmap.layers.base` names `onebigmap.layers.port` instead. (D33)
  - expect: `git grep -n 'onebigmap\.layers\.' -- docs/sprints/remaining/sprint-faab97-foundation.md`
    finds one line, and it says `onebigmap.layers.port`.
  - actual [one line, `:204`, `onebigmap.layers.port`]

- [x] **P40.** (check before the seal) In `docs/interface-spec.md`, Parcel source port,
      the Returns table: add the P40 row after the `get_by_point` row. (D34)
  - expect: the table has five rows, in the order the code block declares the methods.
  - actual [five rows: point, bbox, owner, deed, recent sales. The suite still reads `495 passed`]

P40 row:

```markdown
| `get_by_bbox` | Every parcel that intersects the bbox, a shared edge included. May over-return; the engine re-filters |
```

- [x] **P41.** (check before the seal) In `README.md`, Repo structure: the tree's
      `layers/` entry is `base.py` again, and the P37 line becomes the P41 line. (D33,
      corrected)
  - expect: `git grep -n 'base\.py\|port\.py\|packaged by feature' -- README.md` finds
    three lines: the P41 line, `parcels/port.py` and `layers/base.py`.
  - actual [three lines: `README.md:71`, the P41 line; `:97`, `parcels/port.py`; `:101`, `layers/base.py`]

P41 line:

```markdown
Ports and adapters, packaged by feature. A `port.py` is a port: its adapters each wrap a different outside system and can stand in for one another. A `base.py` is an extension point: every implementation runs and adds its own answer.
```

- [x] **P42.** (check before leg e) In
      `docs/sprints/remaining/sprint-faab97-foundation.md`, leg e's done-when line names
      `onebigmap.layers.base` again. (D33, corrected)
  - expect: `git grep -n 'onebigmap\.layers\.' -- docs/sprints/remaining/sprint-faab97-foundation.md`
    finds one line, and it says `onebigmap.layers.base`.
  - actual [one line, `:204`, `onebigmap.layers.base`]

- [x] **P43.** (check before the seal) In `docs/interface-spec.md`, Parcel source port,
      the Returns table: the `get_by_point` row becomes the P43 row. No test reads the
      Returns table. (D35)
  - expect: `git grep -n 'contains the point' -- docs/interface-spec.md` prints nothing,
    and `uv run --locked pytest -q` reads `495 passed`.
  - actual [the grep prints nothing; `495 passed`]

P43 row:

```markdown
| `get_by_point` | Every parcel that intersects the point, so a point on a shared lot line returns both neighbors. Stacked condominium parcels share a footprint. No MVP route calls it; the viewer selects parcels from `/parcels` features |
```

## Coding Agent's Checklist: follow-up (D33)

**NEW WHITELIST**: none. F57 touches `src/onebigmap/parcels/` and `tests/parcels/` only.

Rules 1, 3, 5 and 11 of the Agent Checklist above apply. The doc edits are done: P37–P40,
in the commits before this checklist's handoff.

### TURN 7: base.py becomes port.py

- [x] **F57.** (check before the seal) Rename the parcel port module and its test file.
      (D33)
  - What must hold:
    1. `src/onebigmap/parcels/base.py` is now `src/onebigmap/parcels/port.py`, and
       `tests/parcels/test_base.py` is now `tests/parcels/test_port.py`. Both moves are
       renames git can follow, in one commit: rename with `git mv`, and change only names
       in the same commit.
    2. Every import and every mention of the old module or file name under `src` and
       `tests` names the new one. That includes the test file's docstring and the helper
       docstrings that say `base.py`.
    3. No module is left at the old name, and nothing re-exports from it.
    4. Nothing else changes: the same 11 test functions, and no docstring or comment
       changes beyond the names.
  - expect: `uv run --locked pytest -q` reads `495 passed`, 16 of them under
    `tests/parcels`.
  - expect: `git grep --untracked -nE 'parcels\.base|base\.py|test_base' -- ':/src' ':/tests'`
    prints nothing.
  - expect: `git log --follow --format=%h -- src/onebigmap/parcels/port.py | tail -1`
    prints `d474559`, the commit that added the port. The same command on
    `tests/parcels/test_port.py` prints that commit too.
  - actual [all three held. `6f33b22` holds both moves, made with `git mv`, and ten
    changed lines, each a name: three docstring lines that said `base.py`, the two
    imports, four uses of the module, and one test's name. Git reads `port.py` as a
    100% rename and `test_port.py` as 93%. The suite reads `495 passed`, 16 of them
    under `tests/parcels`, with the same 11 test functions. The grep prints nothing.
    `git log --follow` prints `d474559` for both files, and
    `import onebigmap.parcels.base` raises `ModuleNotFoundError`. Bytecode from the
    old names is left in two gitignored `__pycache__` folders, unimportable, and
    nothing was deleted. The test's name: `test_the_spec_block_names_what_base_exports`
    is now `test_the_spec_block_names_what_port_exports`, because the `base` in it is
    the module's name (item 2). F54–F56 and C19 above name it by its old name. These
    results are a second commit, since `--follow` reads the rename only once it is
    committed.]

- [x] **C21.** Search the whole repo for the old module names, leaving out the records:
      `git grep --untracked -nE 'parcels\.base|parcels/base' -- ':/' ':!docs/sprints/reviews' ':!docs/sprints/completed' ':!docs/reading' ':!docs/DEVLOG'`
  - expect: one line, `sprint-faab97-foundation.md:96`, leg a's ticked D22 follow-up. It
    records what was done then, under the old name, and stays.
  - actual [one line, `:96`, leg a's ticked D22 follow-up. The pattern can't see one
    more: `:103`, leg a's ticked D28 follow-up, names `tests/parcels/test_base.py`. It
    is the same kind of record as `:96`, and the sprint file is outside F57's files,
    so it is unchanged.]

## Sources

- https://typing.python.org/en/latest/spec/protocol.html — protocol attributes are readable and writable by default, and a property makes one read-only; an explicit subclass can use the protocol's method bodies as defaults; `isinstance` fails without `@runtime_checkable` (D25, D26)
- https://docs.python.org/3/library/typing.html — `get_protocol_members` and `is_protocol`, both added in 3.13 (F45, P33)
- https://docs.python.org/3/library/dataclasses.html — `frozen=True` blocks assignment and raises `FrozenInstanceError`; the page doesn't say a list inside stays changeable, which is tested here, not cited (D24)
