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

## TURN 3: D15, `layer_version` and the two digests (2026-10-06)

The checklist was re-read at `5e5f24f`, which adds F30 to TURN 6, a third search to C12 and a note to P11. None of it changes this turn.

- [x] **F19.** `spec_example` in `tests/contract/test_spec_tables.py` parses the first `json` block under a heading, and `test_the_answer_fixture_is_the_specs_example` compares it with `answer_json`. The module docstring gains one sentence, since not every test there reads a table now.
  - expect held: red at first, for one reason. The spec's example had one more item, `layer_version`, and the other 20 were identical. Suite: `5 failed, 395 passed`.
- [x] **F20.** The three fields, in the five files named.
  - `fields.py`: `VERSION_PATTERN` beside `NAME_PATTERN`, with a docstring. `Version` on that pattern. `FileDigest` on `^[0-9a-f]{12}$`.
  - `answer.py`: `layer_version: Version`, under `layer`.
  - `dossier.py`: `threshold_digest` and `region_digest`, both `FileDigest`, under `threshold_set`. Its `fields` import now wraps, since one more name passes 88 columns.
  - `conftest.py`: `answer_json` gains `"layer_version": "1"` under `"layer"`.
  - `test_dossier.py`: `dossier_json` gains the two digests from the spec's example.
  - expect on the way, fixture changed and model not: `150 failed, 250 passed`, and F19 turned green. **The count needed reconciling, and it reconciles exactly:**
    - Of the 368 tests that existed at review time, 119 fail as the files stand now.
    - 35 of those are the cases TURN 2 moved to `rejects_at`. In the review's form they passed here, because they matched nothing, or matched a word the extra-key error also holds.
    - That leaves 84, the review's number: 80 on the extra key, and the four spec-table tests still red.
    - The other 31 are TURN 2's new tests. Each loads the fixture.
  - **One wording that differed:** not every test that loads `answer_json` fails in that state. Seven in `test_answer.py` still pass, because they expect a rejection and get one: `test_unknown_keys_are_rejected`, `test_dropped_statistics_are_rejected` (3), `test_detail_rejects_a_numpy_scalar` (2) and `test_fetched_at_must_be_utc`.
  - expect on the way, models changed and `dossier_json` not: held. `17 failed, 383 passed`, all 17 in `test_dossier.py`, each on "Field required".
  - expect held, all five files changed: `400 passed`, and F19 is green.
- [x] **F21.** Tests for the new fields.
  - `test_fields.py`: `test_the_version_half_accepts_layer_versions` and `test_the_version_half_rejects`, beside the name-half tests, on `re.fullmatch(VERSION_PATTERN, ...)`.
  - `test_answer.py`: `test_layer_version_is_the_version_half`, with `rejects_at`.
  - `test_dossier.py`: `test_a_digest_is_twelve_lowercase_hex_characters`, four values for each digest. It asserts on `loc` inline. That file has no `rejects_at` yet, and leg a's Follow-up list carries the line that adds one, so this test neither adds the helper nor adds a call to `rejects` with no match. The counts in that line still read 15 and 3.
  - expect held: four versions accepted and five rejected, three values rejected at `layer_version`, and eight digest values rejected at their field.
- [x] **End of TURN 3.** `uv run pytest -q`: `420 passed`.
  - expect held: no failures. The 25 new passes are F19, F21's 20 cases and the four spec-table tests that TURN 1 turned red.
- **Beyond the checklist:** the new types were checked the way TURN 2's tests were, with one mutated module served from memory at a time. Unplanted, all 420 pass.

  | Plant | Fails |
  |---|---|
  | `layer_version: Version` → `NonEmptyStr` | `test_layer_version_is_the_version_half` for `slope@1` and `1.` |
  | `VERSION_PATTERN` without `^` and `$` | the same two. The `fullmatch` tests can't see it, since `fullmatch` anchors by itself. The model test can, because Pydantic searches |
  | `threshold_digest: FileDigest` → `str` | its four rows |
  | `region_digest: FileDigest` → `str` | its four rows |
  | `FileDigest` takes `A-F` too | the `uppercase` row of each digest |
  | `FileDigest` takes 12 or more | the `too-long` row of each digest |

- **Seen on the way, not acted on.** Both are tests that passed in a half-way state for the wrong reason. Neither is in the checklist.
  - `test_detail_rejects_a_numpy_scalar` holds `built_with_detail` inside a bare `pytest.raises(ValidationError)`, and `built_with_detail` loads the fixture first. So it passes whenever the fixture stops loading. Its neighbour `test_detail_rejects_a_non_json_value` asserts `loc == {"detail"}` and failed, as it should.
  - With the digests missing, `test_a_worst_verdict_that_disagrees_is_rejected` and its null twin in `test_dossier.py` still passed. Their match is the bare field name `worst_verdict`, which the clipped `input_value=` in a "Field required" error also holds ([h-648b9a]). The Follow-up line for that file counts calls with no match. A bare field name as the match is the same weakness.

## Between TURN 3 and TURN 4: two fixes the maintainer ordered (2026-10-06)

Both come from "Seen on the way" above. Neither is a checklist item, and no test was added.

- [x] `test_detail_rejects_a_numpy_scalar` now asserts `loc == {"detail"}`, as its neighbour does.
  - Checked: with the fixture carrying a key the model doesn't know, both cases fail. Before the fix both passed.
- [x] `test_a_worst_verdict_that_disagrees_is_rejected` and its null twin now match `worst_verdict must equal`, a phrase from the model's message.
  - Checked: with every dossier record short a required field, both fail. Before the fix both passed.
- [x] Leg a's Follow-up line for `test_parcel.py` and `test_dossier.py` now covers a match on a bare field name as well. Four such calls are left in `test_dossier.py`: `verdict_counts` twice, `threshold_set` and `aggregate`. `test_parcel.py` has none.
- Suite: `420 passed`.
- **Seen on the way, not acted on:** `test_an_open_ring_is_rejected` in `test_parcel.py` matches `"ring"`, which the `String` and `string` in Pydantic's own messages also hold. It isn't a field name, so the widened line doesn't name it.

## TURN 4: D12, `rule` tied to `verdict` (2026-10-06)

- [x] **F22.** In `answer.py`, `RULE_VERDICTS` and `NO_RULE_VERDICTS` sit beside `NO_VALUE_VERDICTS`, each with a docstring. `unknown` is in neither. Two checks follow the `stale` rule in `_rules`. Each message is a fixed sentence: "pass, flag and fail answers carry a rule" and "info, unavailable, not_evaluated and not_applicable answers have a null rule". The f-string message for the no-value verdicts, which the checklist says to leave, is as it was.
  - `test_the_ranked_verdicts_are_the_ones_that_carry_a_rule` in `test_dossier.py` holds `set(RANKED_VERDICTS) == RULE_VERDICTS`.
  - expect held: `1 failed, 420 passed`. The one failure was `test_info_may_carry_a_value`, rejected by the null-rule message.
- [x] **F23.** In `test_answer.py`:
  - `test_info_may_carry_a_value` and `test_value_is_null_for_the_no_value_verdicts` set `rule=None` with the verdict.
  - Rejected, each on a phrase from its message: `test_pass_flag_and_fail_need_a_rule` (three verdicts), `test_info_takes_no_rule`, `test_not_evaluated_and_not_applicable_take_no_rule` (two) and `test_unavailable_takes_no_rule`. The last three verdicts are built with `no_value()`, and `unavailable` has its method and a caveat.
  - Accepted: `test_unknown_takes_a_rule_or_none` (with and without), `test_a_null_value_under_pass_keeps_its_rule` with the flowline rule, and `info` with a null rule, which is `test_info_may_carry_a_value` as updated.
  - expect held: no failures.
  - **One wording that differed:** F23 says `rule=None` leaves each record in `test_value_is_null_for_the_no_value_verdicts` breaking one rule. That is true of three of the four. The `unavailable` record still has the fixture's method and no caveat, so it breaks those two rules as well. With the null-value rule removed, the other three load and `unavailable` is rejected on its method. The test fails all four ways, so it still does its job. Giving that row its method and a caveat would make the sentence true. It is as ordered.
- [x] **End of TURN 4.** `uv run pytest -q`: `431 passed`.
  - expect held: no failures. The 11 new passes are F22's one test and F23's ten cases.
- **Beyond the checklist:** the two rules were planted against, as before, with `answer.py` served from memory. Unplanted, all 431 pass.

  | Plant | Fails |
  |---|---|
  | delete the `raise` of "carry a rule" | `test_pass_flag_and_fail_need_a_rule`, all three |
  | delete the `raise` of "have a null rule" | the four rejections: `info`, `not_evaluated`, `not_applicable`, `unavailable` |
  | `unknown` joins `NO_RULE_VERDICTS` | `test_unknown_takes_a_rule_or_none[with-a-rule]` |
  | `unknown` joins `RULE_VERDICTS` | `test_unknown_takes_a_rule_or_none[without-a-rule]`, F15's `unknown` round trip and the set test in `test_dossier.py` |
  | `info` leaves `NO_RULE_VERDICTS` | `test_info_takes_no_rule` |
  | `fail` leaves `RULE_VERDICTS` | its row of `test_pass_flag_and_fail_need_a_rule` and the set test |

## Between TURN 4 and TURN 5: two fixes the maintainer ordered (2026-10-06)

Neither is a checklist item, and no test was added.

- [x] `test_value_is_null_for_the_no_value_verdicts` gives its `unavailable` record a method and a caveat, so F23's sentence is now true of all four: each record breaks one rule. The test is parametrized over the changes to make, and its four ids are as they were.
  - Checked: with the null-value rule removed, all four records load. Before the fix the `unavailable` one was rejected on its method.
- [x] `test_an_open_ring_is_rejected` in `test_parcel.py` matches `ring must end where it starts`, not `ring`.
  - Checked: with the ring rule removed and a pattern error planted on `county_fips`, the test fails. Before the fix it passed there, on the `ring` in "String should match pattern".
  - The Follow-up line is unchanged. It had no call to name once this one was fixed.
- Suite: `431 passed`.

## TURN 5: D14, bounds (2026-10-06)

- [x] **F24.** `PositiveNumber` sits beside `Number` in `fields.py`, with the bound on each member, as written. `resolution_m` and `positional_error_m` are `PositiveNumber | None` in `answer.py`.
  - A probe on both forms confirmed the reason the checklist gives. With the bound on each member, the JSON Schema says `exclusiveMinimum: 0` for the integer and for the number. With it on the union, the schema says `"gt": 0`. The two validate alike.
  - Tests: `test_resolution_is_greater_than_zero` rejects `0`, `-10` and `-0.0` at `resolution_m`. `test_a_resolution_under_a_metre_is_accepted` takes `0.5`. `test_a_positional_error_is_greater_than_zero` rejects `0` and `-5` at `positional_error_m`, with a basis set.
  - expect held: no existing test failed. With the source changed and no new test, the suite read `431 passed`, and both int-stays-int tests passed.
- [x] **F25.** Two checks close the number branch of `_rules`: a number `value` is not negative, and a `fraction` is at most 1. `detail` is untouched.
  - Tests: `test_a_value_outside_its_units_range_is_rejected` has one row per unit and the `1.5` fraction, each on a phrase from its message. `test_the_edges_of_a_units_range_are_accepted` takes `0`, `1` and `1.0` as `fraction`, `250.0` as `percent` and `-0.0` as `m`.
  - expect held: no existing test failed. With the rule in and its tests not yet written, the suite read `437 passed`.
- [x] **End of TURN 5.** `uv run pytest -q`: `448 passed`.
  - expect held: no failures. The 17 new passes are F24's six cases and F25's eleven.
- **Beyond the checklist:** nine plants, one module served from memory at a time. Unplanted, all 448 pass.

  | Plant | Fails |
  |---|---|
  | delete the `raise` of "is not negative" | the five negative rows |
  | delete the `raise` of "is at most 1" | the `1.5` row |
  | `value < 0` → `<= 0` | the `0` and `-0.0` edges, and `test_the_specs_pairs_are_accepted[0.0-min-m]` |
  | `value > 1` → `>= 1` | the `1` and `1.0` edges |
  | the upper bound applied to every unit | 65 tests, the fixture's `2.3` percent among them |
  | `resolution_m` back to an unbounded number | its three rows |
  | `positional_error_m` back to an unbounded number | its two rows |
  | `PositiveNumber` with `ge=0` | `0` and `-0.0` for `resolution_m`, and `0` for `positional_error_m` |
  | `PositiveNumber` as a float only | both int-stays-int tests. This is C10's M6 as it reads after this turn |

- **Seen on the way, not acted on.**
  - Moving the bound from each member onto the union, `Annotated[int | float, Field(gt=0)]`, leaves all 448 tests green. Only the JSON Schema changes, and no test reads it. `test_the_datetime_rules_appear_in_the_json_schema` in `test_fields.py` is the precedent for a test that would.
  - `Number` has no user left. `answer.py` was its only importer, and the checklist puts `PositiveNumber` beside it, so it stays.

## Between TURN 5 and TURN 6: two fixes the maintainer ordered (2026-10-06)

Neither is a checklist item.

- [x] `test_the_bound_appears_in_the_json_schema` in `test_answer.py` holds the schema of `resolution_m` and of `positional_error_m` to `exclusiveMinimum: 0` on the integer and on the number.
  - Checked: with the bound moved onto the union, both cases fail. Before, that plant left all 448 tests green.
- [x] `Number` is gone from `fields.py`. What its comment said, that an int stays an int and a float stays a float, now opens the comment on `PositiveNumber`.
  - Checked: nothing in `src` or `tests` names it. In `docs` only this file and the checklist's F24 do, as history.
- Suite: `450 passed`. The two new passes are the schema test's cases.

## TURN 6: D13, D16 and three small fixes (2026-10-06)

F26 and F27 went in tests first, so each was seen red before its source change turned it green.

- [x] **F26.** `_UNAVAILABLE_METHOD` is `_REQUEST_FAILED`, under a comment saying it is the text of the `method` field on an `unavailable` answer. The pattern is `request failed: [A-Za-z_][A-Za-z0-9_]*`, still used with `fullmatch`. P8 is in the spec's Verdicts section.
  - Tests: `test_unavailable_needs_the_method_format` gains the four rows. `test_unavailable_names_the_exception_class` accepts `SourceUnavailable` and `TimeoutError`.
  - With the rows in and the old pattern still there, the four new rows failed and nothing else did: `4 failed, 450 passed`.
  - expect held: the five rows already there are still rejected, and no existing test broke. `456 passed`.
- [x] **F27.** D13. A check beside the `stale` rule rejects an `unavailable` answer with `from_cache` true: "an unavailable answer is never served from the cache".
  - Tests: `test_unavailable_is_never_served_from_the_cache`, an otherwise valid `unavailable` record with `from_cache` true, fresh and stale.
  - With the tests in and no rule, both failed: `2 failed, 456 passed`.
  - expect held: no existing test failed. `458 passed`.
- [x] **F28.** D16. `is_numeric` is in `fields.py`, moved as it was. `answer.py` imports it, and `format_number` uses it: `if not is_numeric(value):`.
  - Tests in `test_fields.py`: `test_is_numeric` for the seven Python values, and `test_is_numeric_on_a_numpy_scalar` for the four NumPy ones. None was skipped.
  - run held: the search finds one definition in `fields.py`, an import and a use in `answer.py`, an import and a use in `formats.py`, and the new tests. Nothing else.
  - `469 passed`. With the move made and no new test, the suite read `458 passed`.
- [x] **F29.** The `LayerAnswer` docstring gains one sentence, citing `[t-06dd86]`.
  - expect held: the sentence is true as written. A probe on the model showed assignment raise `frozen_instance`, a blank caveat appended and a NaN put in `detail` with no error, and a changed answer built as a new record with `model_validate`. `t-06dd86` is in `techdebt.md`.
- [x] **F30.** `rejects` in `test_answer.py` takes `match` as a required argument, under the one-line comment. The helpers in `test_parcel.py` and `test_dossier.py` are as they were.
  - expect held: no test result changed, `469 passed`. A call with no match raises `TypeError: rejects() missing 1 required positional argument: 'match'`.
- [x] **End of TURN 6.** `uv run pytest -q`: `469 passed`.
  - expect held: no failures. The 19 new passes are F26's six cases, F27's two and F28's eleven.
- **Beyond the checklist:** nine plants, one module served from memory at a time. Unplanted, all 469 pass.

  | Plant | Fails |
  |---|---|
  | the pattern back to `\S+` | F26's four new rows |
  | the pattern takes a dot | the `httpx.ReadTimeout` row |
  | the pattern takes a leading digit | the `503` row |
  | `fullmatch` → `match` | three rows: `read timed out`, `ReadTimeout('')` and `httpx.ReadTimeout` |
  | delete the `raise` of "never served from the cache" | both of F27's cases |
  | the cache rule only when `stale` | F27's fresh case |
  | `is_numeric` without its bool check | F28's `True` and `False` rows, and three tests in `test_formats.py`, now that `format_number` shares the guard |
  | `is_numeric` for floats only | ten tests, F28's `1` row among them |
  | `format_number` without its guard | the three `test_formats.py` tests that feed it a bool |

- **Seen on the way, not acted on:** F30's comment says never to pass a bare field name, and eleven calls in `test_answer.py` do: `units` three times, `statistic` three times, `positional_error_basis` twice, and `stale`, `method` and `caveat` once each. One of them, `test_dropped_statistics_are_rejected`, is a field's own enum rejecting, which is `rejects_at`'s job. The other ten each have a message with a phrase to match.

## Between TURN 6 and TURN 7: one fix the maintainer ordered (2026-10-06)

Not a checklist item, and no test was added.

- [x] The eleven calls in `test_answer.py` that matched on a bare field name no longer do.
  - Ten match a phrase from the model's message: "number value has units", "string value has null units", "null value has a null statistic and null units" (twice), "number value has a statistic", "null exactly when positional_error_m is null" (twice), "stale answer is served from the cache", "answer's method is 'request failed" and "caveat describing the failure".
  - `test_dropped_statistics_are_rejected` uses `rejects_at(answer_json, "statistic")`.
  - Checked: no call to `rejects` in that file is given a field name. With the model short of `layer_version`, so that the fixture carries a key it doesn't know, the three dropped-statistic cases fail. Before the fix they passed there.
- Suite: `469 passed`.

## TURN 7: closing checks (2026-10-06)

- [x] **C10.** Each defect was planted and the suite run. The plants were served from memory through the import system, which the maintainer allowed, so the tree was never edited and `git diff --stat` showed nothing after the runs. Unplanted, all 469 pass.
  - expect held: every plant fails at least one test, and the test the checklist names is among the failures each time.

  | Plant | Failed | Among them |
  |---|---|---|
  | `is_numeric` without `and not isinstance(value, bool)` | 5 | `test_is_numeric[True-False]` (F28) |
  | `NonEmptyStr` → `str` in `value` | 2 | `test_a_blank_categorical_value_is_rejected[   ]` (F12) |
  | `stale and not from_cache` → `stale != from_cache` | 2 | `test_a_cache_hit_that_is_not_stale_is_accepted` (F11) |
  | `source_date: date \| None` → `NonEmptyStr \| None` | 4 | `test_source_date_is_a_date` (F13) |
  | `PositionalErrorBasis \| None` → `NonEmptyStr \| None` | 1 | `test_a_basis_outside_the_list_is_rejected` (F14) |
  | `positional_error_m` → `Annotated[float, Field(gt=0)] \| None` | 2 | `test_an_int_positional_error_stays_an_int` (F17) |
  | `is Verdict.UNAVAILABLE` → `in NO_VALUE_VERDICTS`, on the method rule | 32 | `test_each_kind_of_record_round_trips` for three kinds (F15), in `test_answer.py` itself |
  | delete the `raise` of "carry a rule" (TURN 4) | 3 | `test_pass_flag_and_fail_need_a_rule`, all three |
  | delete the `raise` of "have a null rule" (TURN 4) | 4 | `test_info_takes_no_rule` and the three beside it |
  | delete the `raise` of "is not negative" (TURN 5) | 5 | the five negative rows |
  | delete the `raise` of "is at most 1" (TURN 5) | 1 | the `1.5` row |
  | delete the `raise` of "never served from the cache" (TURN 6) | 2 | both cases of `test_unavailable_is_never_served_from_the_cache` |

  - The sixth plant needs `Annotated` and `Field`, which `answer.py` doesn't import, so the planted copy imported them too.
- [x] **C11.** `uv run pytest tests/contract/test_answer.py --cov=onebigmap.contract.answer --cov-branch --cov-report=term-missing`.
  - expect held: 100%. 67 statements with none missed, 44 branches with none partial, and nothing under Missing. 173 tests passed.
- [x] **C12.** The three searches.
  - First: no hits. Its positive control finds `def rejects_at` in `test_answer.py`.
  - Second: hits in the spec, `answer.py`, `dossier.py`, `conftest.py`, `test_answer.py` and `test_dossier.py`, as expected. **One more file than listed:** `test_fields.py`, where the name `test_the_version_half_accepts_layer_versions` holds the string. That is F21's test, not a leftover.
  - Third: no hits. Its positive control finds 15 calls in `test_parcel.py`.
- [x] **P11.** In the sprint file, D12 to D16 and the F11 to F18 line are ticked, each checked at the code. The last line, about `test_parcel.py` and `test_dossier.py`, is left open. In the checklist all 39 boxes are ticked: P1 to P11, C9 to C12, F11 to F30 and the four "End of TURN" lines. The 19 boxes still open there are text to paste, inside the P3, P9 and P10 blocks.
  - TURN 1's items were the first coding agent's. Before ticking them, each was confirmed in place. The LayerAnswer table has 21 rows and its example 21 keys. The Dossier table has 9 rows and its example 9 keys. The pasted sentences, Watches and filed IDs of P4, P6, P7, P8, P9 and P10 are each found once in the file the checklist names.
- [x] **End of TURN 7.** `uv run pytest -q`: `469 passed`.
- **Handled by design; verify.** The checklist lists three of these under "Already tracked, and handled by design". They have no box and belong to no turn.
  - One cross-field error at a time (N9): held. A record breaking three cross-field rules reported one error, then the next once that was fixed, then the third, and then loaded.
  - `pass` or `fail` with a null `value` (E1): held. "the verdict is evaluated as if the distance exceeded it" is the last line of the spec's Distance keys.
  - A stale answer needs no particular caveat (N11): not checked. It needs `docs/design.md`, Why two timestamps, and this leg's reading list says not to open that file. It was checked afterwards, with the maintainer's leave: see below.

## After TURN 7: N11, and the paste blocks (2026-10-06)

- **N11, a stale answer needs no particular caveat: held.** The maintainer allowed the read of `docs/design.md`, Why two timestamps. Only that section was opened. It says an answer served past its cache lifetime "says so in a field, `stale`, not only in a caveat", and that "a fact read out of a caveat's wording turns that wording into a hidden contract". So the fact lives in the field, and the record rightly checks no caveat on a stale answer.
- **The paste blocks are all in place.** The maintainer asked for the pastes to be performed. They already were, in TURN 1, and a line-by-line check found nothing to add.
  - Every line of every block, P1 to P7, P9 and P10, is in the file its item names. P4's text sits inside the `rule` text paragraph, before "Numbers follow", and that paragraph shows five example strings. P8's sentence is in the spec once.
  - The blocks for leg a, leg e, [s-2dd81c], housekeeping and tech debt each sit in their file as one run of lines, in order. P9's and P10's are the last lines of their files, so both were appended.
- **The 19 boxes still open in the checklist are not pastes waiting to be done.** They are the boxes inside the text that was pasted, and each item's state is kept in the file it was pasted into.
  - P3's six are the sprint file's follow-ups, ticked there in TURN 7.
  - P9's eleven are housekeeping items, open on purpose: three stack notes waiting for a stack-notes review, and one kit item with its seven parts.
  - P10's two are tech-debt items, deferred on purpose.
  - They are left as they were. Ticking them in the checklist would say thirteen filed items were done.
