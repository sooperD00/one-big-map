# Expectation Notes

e-faab97-a-foundation-parcel-port.md

Files under review, as they stand at `752731b` (added in `d474559`):
`src/onebigmap/parcels/__init__.py`, `src/onebigmap/parcels/base.py`,
`tests/parcels/test_base.py`.

Field meanings and status values: `~/repos/sprinter-kit/templates/docs/reviews/e-template.md`.

## Expect -- write first and freeze

Written after reading the three files and before reading the spec, the design doc,
the sprint file or the repo tree.

### `__init__.py` (`src/onebigmap/parcels/__init__.py`)

Expected: 2026-10-10 · Compared: pending

| E# | Expect | Status | Evidence | Found by | Lands in |
|---|---|---|---|---|---|
| E1 | Importing the package has no side effects: no adapter, HTTP client or registry is loaded by `import onebigmap.parcels` | pending | | | |
| E2 | The package says where outside code imports the port from (root re-exports with `__all__`, or `.base` by rule), and that matches the one-door rule the contract package follows | pending | | | |

### `base.py` (`src/onebigmap/parcels/base.py`)

Expected: 2026-10-10 · Compared: pending

| E# | Expect | Status | Evidence | Found by | Lands in |
|---|---|---|---|---|---|
| E3 | Every method name, parameter name, parameter order, type and return type equals the interface spec's, and so do the three attributes | pending | | | |
| E4 | The four situations in the module table (nothing found, outside coverage, upstream failure, over `limit`) are the spec's full list, and each one says which methods it applies to | pending | | | |
| E5 | `limit` has a stated domain (minimum, maximum, what zero or a negative does) and a stated owner for checking it: the caller or the adapter | pending | | | |
| E6 | Each input's domain is stated: lon/lat order and range, bbox corner order and the antimeridian, `county_fips` format, `apn_normalized` being the contract's normalized form, whether `since` is inclusive, the unit of `min_assessor_acres` | pending | | | |
| E7 | `Page` is immutable all the way down, or says it isn't: a frozen dataclass holding a `list` can still have the list changed, and it can't be hashed | pending | | | |
| E8 | `truncated` can be computed by an adapter and has one meaning at the boundary: exactly `limit` matches gives `False`. `get_by_point` returning a bare `list` with no `limit` is stated as bounded by nature | pending | | | |
| E9 | `SourceUnavailable` is the only exception an adapter may let out for upstream trouble, it says which source failed, and it keeps the original cause (`raise ... from`) | pending | | | |
| E10 | A caller can tell "this adapter does not cover that county" from "covered, and nothing matched" when it needs to; if both return empty, a doc says who checks `coverage` first | pending | | | |
| E11 | A real adapter class can satisfy the protocol under the project's type checker, including one whose `name`, `version` and `coverage` are constants or read-only (a plain `name: str` in a `Protocol` declares a writable attribute) | pending | | | |
| E12 | The port imports only the standard library and the contract package's root; nothing from an adapter, a web framework or an HTTP library | pending | | | |
| E13 | Result order is defined where it changes the answer: which parcels come back when `truncated=True`, and whether a list may hold duplicates | pending | | | |
| E14 | Timeouts, retries and cancellation have a stated owner: the "after retries" wording puts retries inside the adapter, and a doc says so | pending | | | |

### `test_base.py` (`tests/parcels/test_base.py`)

Expected: 2026-10-10 · Compared: pending

| E# | Expect | Status | Evidence | Found by | Lands in |
|---|---|---|---|---|---|
| E15 | Every signature is pinned on name, order, annotation, return type and `async`, and so are the three attributes; changing any one of them in `base.py` fails a test | pending | | | |
| E16 | The test's own copy of the signatures (`SPEC`) is tied to the spec document, by a check or by a written rule, so the two can't drift apart unnoticed | pending | | | |
| E17 | A minimal fake adapter that implements the port exists and is exercised, so the port is shown to be implementable and the type checker has something to check | pending | | | |
| E18 | The behavior table (returns `None`, returns empty, raises `SourceUnavailable`, sets `truncated`) is pinned by tests every adapter must pass, or is written down as owed by the leg that adds the first adapter | pending | | | |
| E19 | `Page` is pinned on field names, field types and frozenness, and on whatever E7 decides about the list inside it | pending | | | |
| E20 | The file is collected and runs alone and in any order, with no network; a second `test_base.py` elsewhere under `tests/` would not collide with it | pending | | | |

### Found in the code

<!-- Findings that did not come from an E row. Filled at step 2. -->

### Mutation runs

<!-- Filled at step 2. -->
