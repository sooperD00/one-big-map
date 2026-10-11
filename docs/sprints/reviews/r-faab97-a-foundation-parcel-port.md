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
- This file holds the decisions. The Agent Checklist is compiled at step 5, from the
  answers.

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

- [ ] **D24.** Decide: does `Page.parcels` become `tuple[Parcel, ...]`? My recommendation:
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

- [ ] **D25.** Decide: do `name`, `version` and `coverage` stay plain writable attributes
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

- [ ] **D26.** Decide: may an adapter class inherit from `ParcelSource`? My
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

- [ ] **D27.** Decide: what is the smallest `limit`, and who rejects a smaller one? My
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

- [ ] **D28.** Decide: do the port's tests read the signatures from the spec, or keep the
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

- [ ] **D29.** Decide: what does `base.py` say in its docstrings, given that the spec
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

- [ ] **D30.** Decide: does the spec say how an adapter raises `SourceUnavailable`? My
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

- [ ] **D31.** Decide: what does `comps` do with a deed whose `get_by_deed` page comes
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

- [ ] **D32.** Decide: is the merge rule for point and bbox lookups across adapters
      written now, or filed? My recommendation: file it as tech debt, because the demo
      loads one adapter and the rule has no caller until a second one loads.
  - Status: tech debt. Check before a second adapter is loaded in one process.
  - Evidence: E13. Spec, Routing: point and bbox lookups "go to every loaded adapter, and
    the results are merged". It doesn't say whether `limit` applies per adapter or to the
    merged result, how `truncated` combines, or what happens to a parcel two adapters both
    return.
  - What a no means: the rule goes into the spec's Routing paragraph now, and [s-8df673]
    leg b tests it with two fake adapters.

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

### D24 and D25: the Page and the protocol attributes

D24 follows D20's reasoning: something that claims to be frozen shouldn't hold a list you can still change. For D25, switching to read-only properties later would loosen the protocol, since a plain attribute satisfies a read-only property too. So waiting costs nothing.

- [ ] Spec code block, base.py:23 and test_page_fields: Page.parcels becomes tuple[Parcel, ...]
- [ ] Watch for [s-8df673] leg b (first adapter): build each Page once with tuple(...); get_by_point keeps returning a list
- [ ] Watch for [s-8df673] leg b: set name, version and coverage as class attributes or in __init__. ClassVar, Final, @property and frozen dataclasses don't satisfy the protocol
D26: no inheritance

One catch on the proposed test: typing.get_protocol_members only exists from Python 3.13 on. I checked: 3.12 doesn't have it. If the project is still pinned to 3.12, use typing_extensions.get_protocol_members, which is already installed with Pydantic.

- [ ] base.py docstring: adapters are plain classes that match ParcelSource by shape. Never subclass it: an unwritten method would run the protocol's empty body and return None
- [ ] [s-8df673] leg b, one test per adapter class: each of the nine protocol members is defined on the class itself, and ParcelSource is not in its __mro__ (get_protocol_members comes from typing_extensions on 3.12)

### D27: limit at least 1

- [ ] Spec, under the port's Situation table: "`limit` is at least 1. Callers guarantee it, and adapters may assume it."
- [ ] Spec, HTTP API 422 row: "a limit under 1 or over its maximum"
- [ ] Watch for [s-8fc4a3] leg a (routes): declare each limit with both bounds, e.g. Query(ge=1, le=2000)

### D28: the parsed block replaces SPEC

If both are kept, every spec change to a signature means three edits: the spec, base.py and the hand-typed table. And the table catches nothing the parse doesn't. You can keep the agent's reason for wanting SPEC, comparing types as objects rather than text. Evaluate the parsed annotation text in base.py's namespace and compare the result with get_type_hints. The spec stays the one source.

- [ ] Test: parse the spec's Parcel source port code block, eval each annotation in onebigmap.parcels.base's namespace, compare with get_type_hints for all six methods
- [ ] Delete the hand-typed SPEC table at test_base.py:11-28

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

- [ ] Spec, Parcel source port: "Raise SourceUnavailable with a message that starts with the adapter's name, `raise SourceUnavailable("maricopa: read timed out") from error`. The message never includes request parameters: caveats reach the CSV's Flags column, and an owner query carries a name."
- [ ] Spec, Verdicts: an unavailable answer's caveat is the exception's message
- [ ] Watch for [s-8df673] leg a (the client): test the message prefix and that __cause__ is kept

### D31: drop the truncated group

- [ ] Spec, comps step 4: add "or when its get_by_deed page is truncated" to the drop rules. The existing "groups were dropped" caveat counts it

### D32: file it

- [ ] [t-<id>] Write the merge rule for point and bbox lookups across adapters. The spec's Routing paragraph says the results "are merged" but not whether `limit` applies per adapter or to the merged result, how `truncated` combines, or what happens when two adapters return the same parcel. It waits because the demo loads one adapter, so the rule has no caller. Lands before a second adapter loads in one process, likely with Option C: put the rule in the spec's Routing paragraph and test it in [s-8df673] with two fake adapters.
      (Found during [s-8df673] review, 2026-10-10.)

## Held for the Agent Checklist

These need no decision. They become F, C and P items at step 5.

- Test gaps from the mutation runs: a seventh method that isn't `async` (M1), a default
  on `limit` (M2), `limit` keyword-only (M3), a default on `truncated` (M4), the class no
  longer a `Protocol` (M5, M6), `SourceUnavailable` under `TimeoutError` (M7), `eq=False`
  on `Page` (M11), a default on `name` (M13).
- `base.py` has no `__all__` (N2).
- A Watch line for [s-8df673] legs b and c: exactly `limit` matches gives
  `truncated=False` (E8).
- already tracked: [h-f7478e]. Pyright's first run reports `test_base.py:67` (N4).

## Agent Checklist

Compiled at step 5.

## Sources

Added at step 5. Every claim above marked "tested" was run on 2026-10-10.
