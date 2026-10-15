# Expectation Notes

e-faab97-a-foundation-parcel-port.md

Files under review, as they stand at `752731b` (added in `d474559`):
`src/onebigmap/parcels/__init__.py`, `src/onebigmap/parcels/base.py`,
`tests/parcels/test_base.py`.

Field meanings and status values: `~/repos/sprinter-kit/templates/docs/reviews/e-template.md`.

## Expect -- write first and freeze

Written after reading the three files and before reading the spec, the design doc,
the sprint file or the repo tree. The Expect column was committed alone in `ff27ad3` and
has not changed since.

Compared on 2026-10-10 against the interface spec, design.md, the sprint file and
[s-8df673]'s sprint file. "Tested" means run that day on Python 3.14.4, Pydantic 2.13.5
and pytest 9.1.1, in a scratch copy outside the repo. Pyright is 1.1.414, run with `uvx`,
since the project doesn't have it yet. A "control" is a planted defect the suite caught.
D numbers point into `r-faab97-a-foundation-parcel-port.md`, beside this file. Fixes and
paste blocks get their F and P numbers at step 5, when the checklist is compiled.

### `__init__.py` (`src/onebigmap/parcels/__init__.py`)

Expected: 2026-10-10 · Compared: 2026-10-10

| E# | Expect | Status | Evidence | Found by | Lands in |
|---|---|---|---|---|---|
| E1 | Importing the package has no side effects: no adapter, HTTP client or registry is loaded by `import onebigmap.parcels` | met | Tested: `import onebigmap.parcels` loads only `onebigmap` and `onebigmap.parcels`, and Pydantic stays unloaded. `__init__.py:1` is a docstring and nothing else | — | — |
| E2 | The package says where outside code imports the port from (root re-exports with `__all__`, or `.base` by rule), and that matches the one-door rule the contract package follows | met elsewhere | Sprint file, leg a Done when: the four names "import from `onebigmap.parcels.base`". README tree, `parcels/base.py`. The root re-exports nothing (tested), which is what keeps E1 true once adapters exist. `base.py` has no `__all__` (N2) | review agent | fix, step 5 (N2) |

### `base.py` (`src/onebigmap/parcels/base.py`)

Expected: 2026-10-10 · Compared: 2026-10-10

| E# | Expect | Status | Evidence | Found by | Lands in |
|---|---|---|---|---|---|
| E3 | Every method name, parameter name, parameter order, type and return type equals the interface spec's, and so do the three attributes | met | Spec, Parcel source port. The spec's code block and `base.py:17-57` give the same six signatures, three attributes, `BBox` and `Page` (tested, by parsing both). Fifteen planted changes each fail a test (controls c1 to c15) | — | — |
| E4 | The four situations in the module table (nothing found, outside coverage, upstream failure, over `limit`) are the spec's full list, and each one says which methods it applies to | met | `base.py:3-8` equals the spec's Situation table, row for row (tested). The spec's second table, what each method returns, is not in the file (N3, N5) | review agent | D29 |
| E5 | `limit` has a stated domain (minimum, maximum, what zero or a negative does) and a stated owner for checking it: the caller or the adapter | gap | Spec, HTTP API: a limit over its maximum is a 422, and nothing gives a minimum. The port section says nothing about `limit` of 0 or below. The layers pass constants (2000, 5000) | review agent | D27 |
| E6 | Each input's domain is stated: lon/lat order and range, bbox corner order and the antimeridian, `county_fips` format, `apn_normalized` being the contract's normalized form, whether `since` is inclusive, the unit of `min_assessor_acres` | met elsewhere | Spec: Conventions (CRS84, longitude first, international acres), the `BBox` comment, Parcel identity (`county_fips`, `apn_normalized`), the Returns table (`since` is "on or after"), HTTP API (a bbox out of order is a 422). `base.py` carries only the `BBox` line. The antimeridian is named nowhere; no county in scope crosses it | review agent | D29 |
| E7 | `Page` is immutable all the way down, or says it isn't: a frozen dataclass holding a `list` can still have the list changed, and it can't be hashed | gap | Tested: `page.parcels.append(x)` works on a frozen `Page`, pyright allows it, and `hash(page)` raises `TypeError`. The spec's code block says `list[Parcel]`. D20 made the Dossier's two lists tuples for this reason | tool | D24 |
| E8 | `truncated` can be computed by an adapter and has one meaning at the boundary: exactly `limit` matches gives `False`. `get_by_point` returning a bare `list` with no `limit` is stated as bounded by nature | partly | Spec: "True when more matched than were returned", so exactly `limit` matches is `False`. [s-8df673] legs b and c test "`limit` parcels with `truncated=True` when more match" and don't name the boundary. `get_by_point`: spec Returns table, stacked condominiums, bounded by nature | review agent | paste, step 5 |
| E9 | `SourceUnavailable` is the only exception an adapter may let out for upstream trouble, it says which source failed, and it keeps the original cause (`raise ... from`) | partly | `base.py:28-29`, a bare class. Spec, ArcGIS REST conventions: "After the last retry, an adapter raises `SourceUnavailable`". Nothing says the message names the source or that the cause is chained. `raise ... from` keeps the cause (tested) | review agent | D30 |
| E10 | A caller can tell "this adapter does not cover that county" from "covered, and nothing matched" when it needs to; if both return empty, a doc says who checks `coverage` first | n/a by design | Spec, Parcel source port, Routing: the engine holds one adapter per county from the region files. Region file format: "`parcel_source` names an adapter whose `coverage` includes the county", checked in [s-8df673] leg b. HTTP API: an unknown county is a 422 | — | — |
| E11 | A real adapter class can satisfy the protocol under the project's type checker, including one whose `name`, `version` and `coverage` are constants or read-only (a plain `name: str` in a `Protocol` declares a writable attribute) | partly | Tested with pyright 1.1.414: an adapter with plain class attributes or attributes set in `__init__` is accepted. `ClassVar`, `Final`, read-only properties and a frozen dataclass are each rejected, because `name: str` in a protocol is writable. Pyright isn't in the project yet ([h-f7478e]) | tool | D25 |
| E12 | The port imports only the standard library and the contract package's root; nothing from an adapter, a web framework or an HTTP library | met | `base.py:11-15`. Importing `Parcel` from `onebigmap.contract.parcel` fails `test_loading.py:61` (control c14) | — | — |
| E13 | Result order is defined where it changes the answer: which parcels come back when `truncated=True`, and whether a list may hold duplicates | partly | Spec: `get_recent_sales` is "newest sale first"; ArcGIS REST conventions order by object id when paging. Routing says point and bbox results from every adapter "are merged", with no rule for `limit`, `truncated` or duplicates across adapters. The demo loads one adapter | review agent | D32 |
| E14 | Timeouts, retries and cancellation have a stated owner: the "after retries" wording puts retries inside the adapter, and a doc says so | met elsewhere | Spec, ArcGIS REST conventions: "Timeouts, retries and concurrency come from app config"; App config format, `timeouts_s` and `retry`. [s-8df673] leg a builds the client | — | — |

### `test_base.py` (`tests/parcels/test_base.py`)

Expected: 2026-10-10 · Compared: 2026-10-10

| E# | Expect | Status | Evidence | Found by | Lands in |
|---|---|---|---|---|---|
| E15 | Every signature is pinned on name, order, annotation, return type and `async`, and so are the three attributes; changing any one of them in `base.py` fails a test | partly | `test_base.py:35-61`. Fifteen controls fail. Five signature changes pass all 491: a seventh method that isn't `async` (M1), a default on `limit` (M2), `limit` made keyword-only (M3), a default on `name` (M13), and the class no longer being a `Protocol` (M5, M6) | tool | fix, step 5 |
| E16 | The test's own copy of the signatures (`SPEC`) is tied to the spec document, by a check or by a written rule, so the two can't drift apart unnoticed | gap | `test_base.py:11-28` is typed by hand. Changing the spec's `get_by_deed` signature, or its truncation row, passes all 491 (M16, M17). `tests/contract/test_spec_tables.py` already parses the spec for the models | tool | D28 |
| E17 | A minimal fake adapter that implements the port exists and is exercised, so the port is shown to be implementable and the type checker has something to check | gap | No class in `src` or `tests` implements the port. The first is [s-8df673] leg b's. A class that inherits the protocol and implements nothing instantiates, and its `get_by_bbox` returns `None` when awaited (tested, N1) | tool | D26 |
| E18 | The behavior table (returns `None`, returns empty, raises `SourceUnavailable`, sets `truncated`) is pinned by tests every adapter must pass, or is written down as owed by the leg that adds the first adapter | met elsewhere | [s-8df673] legs b and c: "The port's behavior table gets tests for these three methods", each of the four situations named | — | — |
| E19 | `Page` is pinned on field names, field types and frozenness, and on whatever E7 decides about the list inside it | partly | `test_base.py:64-74` pins names, types and frozenness. A default on `truncated` (M4) and `eq=False` (M11) pass all 491. The list inside is E7 | tool | fix, step 5; D24 |
| E20 | The file is collected and runs alone and in any order, with no network; a second `test_base.py` elsewhere under `tests/` would not collide with it | met | Tested: the file passes alone and in reverse order, imports nothing that reaches a network, and a second `tests/contract/test_base.py` collects beside it (492 passed). `pyproject.toml` sets `--import-mode=importlib` | — | — |

### Found in the code

Findings that no E-line predicted.

| N# | Finding | Evidence | Found by | Lands in |
|---|---|---|---|---|
| N1 | A class that inherits `ParcelSource` and leaves a method out still instantiates. The missing method is the protocol's own `...` body, so awaiting it returns `None`: no `Page`, no error. | Tested: `get_by_id` and `get_by_bbox` both return `None`. Pyright reports the instantiation (`reportAbstractUsage`); nothing in the suite would. The spec's `regrid` stub is a class that "raises `NotImplementedError` from every method" | tool | D26 |
| N2 | `base.py` has no `__all__`. A star import also brings `dataclass`, `date`, `Protocol` and `Parcel`. | Tested. The contract package holds its public names to `__all__`, with a test (`test_loading.py`) | review agent | fix, step 5 |
| N3 | None of the six methods has a docstring, and neither does `ParcelSource`. `Page.__doc__` is the signature Python generates. The strings under `truncated`, `name`, `version`, `coverage` and `BBox` are read by editors and never stored, so `help()` shows none of them. | Tested: all six `__doc__` are `None`; `ParcelSource.__doc__` is `None`. The spec's Returns table (what `get_by_owner`, `get_by_deed` and `get_recent_sales` promise) is in no source file | review agent | D29 |
| N4 | Pyright reports one error in the test file: assigning to a frozen field. | `test_base.py:67`, `reportAttributeAccessIssue` (tested). The assignment is the point of the test | tool | already tracked: [h-f7478e] |
| N5 | The module docstring is a copy of the spec's Situation table, and nothing compares the two. | Equal today (tested). Deleting the truncation row from the docstring, or writing that `get_by_id` raises, passes all 491 (M8, M9) | tool | D29 |
| N6 | Every failure that crosses the port has one class. A layer's `method` is `request failed: <error class>`, the class name alone, so a timeout, a 429 and a 500 from the parcel source all read `request failed: SourceUnavailable`. | Spec, Verdicts, last bullet. `test_answer.py:444` accepts that string. The upstream class survives only as `__cause__`, and only if the adapter chains it | review agent | D30 |

### Intent pass

Read after the comparison: `docs/ESSAY.md` and `docs/design.md` (commitment 2, "The parcel
source is a plug"; "Why the licensed stub is a national feed"). No memory file exists for
this project, and this session has no conversation search, so those two stood in.

| I# | Intent | What the port does about it | Lands in |
|---|---|---|---|
| I1 | ESSAY, "Precise is not the same as right": the demo deed carried 61 parcels, and dividing by one parcel's acres gives the wrong price. | `comps` sums acres over `get_by_deed(..., limit=2000)`. A truncated page undercounts the acres, which overstates price per acre, the same error. The spec's caveat list says "when results were truncated", and step 4 doesn't say what happens to that group | D31 |
| I2 | design.md, "production plugs in whatever feed the customer licenses". Regrid has no deed ids. | Handled: `get_by_deed` is "empty for an adapter whose source has no deed ids", every Regrid parcel has a null `last_sale_deed_id`, and `comps` makes such a parcel its own group and never calls `get_by_deed` for it. The caveat can key on the null. Nothing to decide | — |
| I3 | ESSAY: every number carries its source. | Each `Parcel` carries `source_name` as `name@version`, so a `Page` needs no provenance of its own. `truncated` is the one fact about the result as a whole, and it has no count: a caveat can say how many came back, never how many matched | D31 |

### Mutation runs

Each row is one change to `src/onebigmap/parcels/base.py` in a scratch copy, then the whole
suite run against the copy. M16 and M17 change `docs/interface-spec.md` instead. A change
the suite still passes has no test that pins it.

| # | Change | Result |
|---|---|---|
| M1 | `:42` a seventh method, `def close(self) -> None: ...`, not `async` | 491 pass |
| M2 | `:44` `limit: int = 2000` in `get_by_bbox` | 491 pass |
| M3 | `:44` `limit` made keyword-only in `get_by_bbox` | 491 pass |
| M4 | `:24` `truncated: bool = False` | 491 pass |
| M5 | `:32` `class ParcelSource:`, no `Protocol` | 491 pass |
| M6 | `:32` `class ParcelSource(abc.ABC):` | 491 pass |
| M7 | `:28` `class SourceUnavailable(TimeoutError):` | 491 pass |
| M8 | `:8` the truncation row deleted from the module docstring | 491 pass |
| M9 | `:5` the docstring says `get_by_id` raises `KeyError` when nothing is found | 491 pass |
| M10 | `:32` `@runtime_checkable` added | 491 pass |
| M11 | `:21` `@dataclass(frozen=True, eq=False)` | 491 pass |
| M13 | `:33` `name: str = "maricopa"` | 491 pass |
| M14 | `:18` the `BBox` docstring says latitude first | 491 pass |
| M16 | spec `:196` `get_by_deed` gains a parameter and renames another | 491 pass |
| M17 | spec `:205` the truncation row says to raise instead | 491 pass |
| controls | c1 a parameter renamed. c2 `get_by_point` returns `Page`. c3 `get_by_deed` not `async`. c4 `Page` not frozen. c5 `version` dropped. c6 `coverage: set[str]`. c7 `BBox` of three floats. c8 `SourceUnavailable(BaseException)`. c9 `lon` and `lat` swapped. c10 a seventh `async` method. c11 a fourth attribute. c12 `Page` gains a field. c13 `limit: float`. c14 `Parcel` imported from the submodule. c15 `name: ClassVar[str]`. M12 `get_by_id` made a `staticmethod`. M15 `parcels: tuple[Parcel, ...]` | each fails 1 or 2 tests, all in `tests/parcels/test_base.py` except c14, which fails `tests/contract/test_loading.py` |

32 changes in all: 17 caught, 15 missed by the whole suite, 0 missed by this file's tests
and caught by another. M10 and M14 are recorded for completeness and need no test: the
first is harmless, and the second is prose.

### Type-check probe

Nine adapter shapes assigned to a `ParcelSource` variable, pyright 1.1.414, standard mode.

| Shape | As written (`name: str`) | With read-only properties in the protocol |
|---|---|---|
| attributes set in `__init__` | accepted | accepted |
| plain class attributes (`name = "maricopa"`) | accepted | accepted |
| `ClassVar[str]` | rejected | rejected |
| `Final` | rejected | rejected |
| read-only `@property` | rejected | accepted |
| frozen dataclass fields | rejected | accepted |
| a method missing | rejected | rejected |
| one method not `async` | rejected | rejected |
| inherits the protocol, implements nothing | rejected at instantiation | rejected at instantiation |

Also from the probe: `page.parcels.append(...)` type-checks, `page.truncated = True`
doesn't, a three-number bbox and a float `limit` are rejected, and
`isinstance(source, ParcelSource)` is rejected because the protocol isn't
`@runtime_checkable` (at run time it raises `TypeError`, tested).

### Notes for the kit

- [x] K1. The review prompt's step 2 still asks "[with what? should this be a table?]". The
  `e-` template already answers it with the Status column.
  (sprinter-kit f27b1f2)
- [x] K2. The prompt says EXPECT is written before the spec, the tree and other docs. It
  doesn't say whether the file under review is read first. The previous `e-` file was
  written before opening the files; this one after. The two aren't comparable.
  (sprinter-kit 2e2127a)
- [x] K3. The template wants `F#`, `C#` and `P#` in "Lands in" at COMPARE. The prompt compiles
  the checklist at step 5. This file writes "fix, step 5" until then. (Open since the
  previous `e-` file's K5.)
  (sprinter-kit 8aaa082)  docs(review): when does agent write F#, C#, P#, and D#
- [c] K4. Nothing defines the `a.6` in the commit subject `review(faab97-a.6)`. It was read
  off the previous review's subjects and the sprint's commit table.
- [x] K5. The prompt names `memory_read`, `conversation_search`, `recent_chats` and
  `/topics/dev-environment.md`. This harness has none of them, and the project's memory
  directory is empty.
  (sprinter-kit 25abc1b)  docs(review): cross-interface guard section (memory harnesses)
- [x] K6. The g- note asks for a docstring written to the ADR draft under
  `sprinter-kit/docs/sprints/drafts/`. The whitelist covers only
  `sprinter-kit/templates/docs/reviews/`.
  (sprinter-kit 1c8f3ad)  docs(review): whitelist sprinter-kit drafts mentioned in instructions

