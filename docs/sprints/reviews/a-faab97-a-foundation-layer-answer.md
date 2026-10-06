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

## TURN 2: quick fixes, tests only (2026-10-06)

All in `tests/contract/test_answer.py`. No source file changed. A second coding agent picked the checklist up here, from the docs alone.

- [x] **F11.** `test_a_cache_hit_that_is_not_stale_is_accepted` sits beside `test_stale_from_cache_is_accepted`: `from_cache` true, `stale` left false.
  - expect held: it loads, with `from_cache` true and `stale` false.
- [x] **F12.** `rejects_at` sits beside `rejects`, as written, with a comment saying why it reads `loc[:1]`. It replaces the `"value"` match in `test_a_bool_value_is_rejected`, the `"layer"` match in `test_layer_is_a_registry_key`, and the nine calls that passed no match. The two blank rows are `test_a_blank_categorical_value_is_rejected`.
  - expect held: the 35 cases behind those eleven calls, and the two new rows, each fail at exactly the field named.
  - **One wording that differed:** only the `"   "` row is rejected by the blank rule alone. `""` is also stopped by `str_min_length=1` on `ContractModel`, so with M2 planted the `""` row still passes and the `"   "` row is the one that fails. Both rows are in, as ordered.
  - No call to `rejects` is left without a match.
- [x] **F13.** `test_source_date_is_a_date` and `test_source_date_rejects_other_shapes`.
  - expect held: `"2024-11-05"` loads as `date(2024, 11, 5)` and dumps as `"source_date":"2024-11-05"`. The four other shapes are rejected at `source_date`.
- [x] **F14.** `test_a_positional_error_with_its_basis_is_accepted` runs over `published`, `map_scale` and `assumed`, and now checks the basis as well as the error. `test_a_basis_outside_the_list_is_rejected` rejects `"surveyed"` at `positional_error_basis`.
  - expect held: three accepted, one rejected.
- [x] **F15.** `test_each_kind_of_record_round_trips`, over six kinds. The four no-value kinds take their changes from `no_value({}, verdict)`. The null value under `pass` is nulled by hand and keeps the fixture's rule.
  - expect held: all six load, and round-trip as JSON text and as Python objects.
- [x] **F16.** The comment in `test_a_non_finite_number_is_rejected` now says why that NaN goes in through Python. `test_a_non_finite_number_read_from_json_is_rejected` splices `NaN`, `Infinity`, `-Infinity` and `1e400` into the JSON text for `value`, `resolution_m` and `positional_error_m`. Every record carries a positional error with its basis before the splice, so the number is the only thing wrong.
  - expect held: all twelve are rejected at the field named. A probe showed `1e400` arrives as a non-finite float (`finite_number`), like the three tokens.
- [x] **F17.** `test_an_int_positional_error_stays_an_int`, beside `test_an_int_stays_an_int`.
  - expect held: `30` with basis `assumed` stays an `int`, and the JSON contains `"positional_error_m":30,`.
- [x] **F18.** `test_the_model_is_frozen`, as `test_parcel.py` has it for Parcel: assigning `answer.stale` raises `ValidationError`.
  - expect held: it passes.
- [x] **End of TURN 2.** `uv run pytest -q`: `4 failed, 395 passed`.
  - expect held: the same four failures as TURN 1, and nothing else. The 31 new passes are all in `test_answer.py`, which is 133 tests.
- **Beyond the checklist:** each "Catches M…" was checked now, not left for C10. A mutated `answer.py` was served from memory through the import system, one defect at a time, so no source file was edited. The plants are C10's table as it applies to today's code. Unplanted, the file's 133 tests pass.

  | Plant | Fails |
  |---|---|
  | M2: `NonEmptyStr` → `str` in `value` | `test_a_blank_categorical_value_is_rejected[   ]` and `test_blank_strings_are_rejected[value-   ]` |
  | M3: `self.stale and not self.from_cache` → `self.stale != self.from_cache` | `test_a_cache_hit_that_is_not_stale_is_accepted` |
  | M4: `source_date: date \| None` → `NonEmptyStr \| None` | `test_source_date_is_a_date`, and three of the four rejected shapes. The integer is rejected either way |
  | M5: `PositionalErrorBasis \| None` → `NonEmptyStr \| None` | `test_a_basis_outside_the_list_is_rejected` |
  | M6: `positional_error_m: Number \| None` → `float \| None` | `test_an_int_positional_error_stays_an_int` |
  | M7: `is Verdict.UNAVAILABLE` → `in NO_VALUE_VERDICTS`, on the method rule | `test_each_kind_of_record_round_trips` for `unknown`, `not_evaluated` and `not_applicable` |
