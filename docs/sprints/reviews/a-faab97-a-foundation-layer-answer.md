# a-faab97-a-foundation-layer-answer.md

Answers to `r-faab97-a-foundation-layer-answer.md`, the Agent Checklist, turn by turn.

## TURN 1: docs (2026-10-06)

- [x] **P1.** The LayerAnswer table gains the `layer_version` row after `layer`. The `rule`, `from_cache`, `resolution_m` and `positional_error_m` rows are replaced, the range bullet follows the `statistic`/`units` bullet, and the example gains `"layer_version": "1"`.
  - expect held: the table has 21 rows, and the example has 21 keys.
- [x] **P2.** The Units table gains the Range column, as written.
- [x] **P3.** In the sprint file:
  - Leg a: the 2026-10-06 Follow-up block follows the 2026-10-03 list.
  - Leg c: the overlap-snap bullet ends its Watch list.
  - Leg e: the three bullets end its Watch list.
- [x] **P4.** The bound-form sentences sit before "Numbers follow [Number formats]".
  - expect held: the paragraph shows five example strings.
- [x] **P5.** The Dossier table gains the two digest rows after `threshold_set`, and the example gains the two digest lines after `"threshold_set"`.
  - expect held: the table has 9 rows, and the example has 9 keys.
- [x] **P6.** `design.md`:
  - Commitment 3 gains the D15/D15a paragraph, after "A verdict is reproducible or it is not evidence."
  - "Why `rule` is a string" ends with the `>=` paragraph.
- [x] **P7.** Watches appended: three bullets to [s-2dd81c] and one to [s-4b092b].
- [x] **C9.** Every check held but one count:
  - No `(MAX|COUNT|BOOLEAN|USD) =` in `enums.py`. The same pattern on `(MEAN|MEDIAN) =` finds 2 lines, so the search works.
  - `KV`/`kV`: exactly the three rejecting tests, at `test_answer.py:145`, `test_formats.py:49` and `test_formats.py:131`.
  - `answer.py:45` reads `value: int | float | NonEmptyStr | None` (D5). The three-way number/string/null rule is at `answer.py:86-100` (D4).
  - The `date`, NaN and NumPy `detail` cases are in `test_answer.py` (D11). The grammar, accept and reject lists and the `fullmatch` test are in `test_fields.py` (D10).
  - **The count that differed:** `test_formats.py:102-134` holds **six** `decimals` tests, not five: override, rounding, `None`, bad values, unit still checked, keyword-only. D1 landed in full, and the difference is one more test than the review counted. I ticked D1 rather than stop over a count.
  - Ticked D5 (both lines), D8, D10, D11, D4 and D1 in the sprint file. D3 and D6 were already ticked (062018b), so the 2026-10-03 list is complete.
- [x] **P8.** The Verdicts bullet ends with the `<error class>` sentence, as the file still carries P8.
- [x] **P9.** Appended `h-b5016f`, `h-62d0cb`, `h-648b9a` and `h-26a1ca` to `housekeeping.md`. Before appending, `git grep --untracked` found each ID only in the review file.
- [x] **P10.** Appended `t-06dd86` and `t-30b755` to `techdebt.md`. Both IDs appeared only in the review file.
- [x] **End of TURN 1.** `uv run pytest -q`: `4 failed, 364 passed`.
  - expect held: the four are `test_field_names_match_the_spec` and `test_nullability_matches_the_spec`, for LayerAnswer and for Dossier. Nothing else failed.
