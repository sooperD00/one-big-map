# Review checks: contract package

From the 2026-10-03 review of `src/onebigmap/contract/`. This pass is read-only: answer each question and change nothing.

## Rules for this pass

1. Don't edit any file.
2. Answer each check by its ID (C1–C8).
3. Back every answer with file and line references, plus a short quote where it helps.
4. If you find nothing, say where you looked.
5. Report anything else you notice under "Also noticed," but don't act on it.

Each check feeds a fix (F) or a spec decision (D) from the same review.

## C1. Verdict ordering (feeds F5)

- Find every place that orders or compares `Verdict` values: `sorted()`, `.sort()`, `min()`, `max()`, `<`, `>`, and any ordering of rows, columns or output by verdict. Include tests.
- Does the interface spec say the `Verdict` order means something, such as severity or display order? Quote the line.

## C2. Statistic and unit pairing (feeds D5)

- Does `LayerAnswer`, or any model that holds both `statistic` and `unit`, validate which combinations are legal? Show the validator, or confirm there is none.
- List the statistic/unit combinations the interface spec uses or implies.

## C3. Parcel identity (feeds D2)

- List every place a parcel is identified: models, cache keys, file or directory names, CSV columns, API routes, test fixtures, and the implementation plan.
- For each, say whether `county_fips` is part of the identity, or only `apn_normalized`.

## C4. NumPy exposure (feeds F7, D10)

- Is NumPy a dependency, directly or through GDAL or another package? Cite `pyproject.toml` or `uv.lock`.
- Is there any existing or planned path where numbers reach `format_number` without first passing through a contract model? Cite the code or the implementation plan.

## C5. Rule text at thresholds (feeds D1)

- List every rule text template, existing or specified, that renders a measured value next to a threshold. For each, give the comparison operator (`>`, `>=`, `<`, `<=`) and the unit.

## C6. `name@version` grammar (feeds D9)

- What grammar does the interface spec give for `name@version` strings? Quote it.
- Compare it with the `NameAtVersion` regex in `fields.py`. List example strings that one accepts and the other rejects.

## C7. Unit member names (feeds F6)

- Does the interface spec name `Unit` members (such as `M`), or only their values (such as `"m"`)?

## C8. Empty strings in fixtures (feeds F2)

- Does any test, fixture or sample data file build a contract model with `""` for a string field? List each one.
