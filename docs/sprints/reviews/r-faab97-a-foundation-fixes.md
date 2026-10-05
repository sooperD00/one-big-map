# Review fixes: contract package (faab97 leg a)

From the 2026-10-03 review of `src/onebigmap/contract/enums.py`, `fields.py`, `formats.py` and `tests/test_smoke.py`, updated with the check answers in `a-faab97-a-foundation-checks.md`. Each fix implements a convention the interface spec already states, or adds a test or a comment.

## Rules for this pass

1. Make only the changes below.
2. Leave `docs/` untouched.
3. These questions are held out for a spec decision, so don't settle them here: rule text at thresholds, the APN-only spots in parcel identity, units for CSV `detail` numbers, legal statistic/unit pairs, unused `Statistic` and `Unit` members, whitespace-only strings, percent vs. fraction, kV, the Verdict display order, the `name@version` grammar, and NumPy scalars in `format_number`. If a fix below would force one of those choices, stop and report.
4. In your summary, label each change with its finding ID (F1–F10). Keep the IDs out of code comments.
5. Run `uv run pytest` and the project's linter before reporting.
6. Don't run git commands that write. I'll commit.

## F1. I did this one -- it was the import in the smoke test

## F2. Enforce "never empty" in the base model

**File:** `src/onebigmap/contract/fields.py`; tests in `tests/contract/test_fields.py`

**Why:** The spec says absent values are `null`, never `""`. Today that holds only where a field uses `NonEmptyStr`. A plain `str` field accepts `""`.

**Do:**
- Add `str_min_length=1` to `ContractModel.model_config`.
- Keep `NonEmptyStr`. It still documents intent at the field.
- Add a test: a `ContractModel` subclass with a plain `str` field rejects `""`.

**Canaries.** Two existing tests expect `""` to be accepted on purpose:
- `tests/contract/test_answer.py:212-214`: `detail["note"] = ""` (`detail` extras are free-form)
- `tests/contract/test_parcel.py:254-260`: `MailAddress` turns blank or whitespace parts into null

Run both right after the config change. If either fails (for example, because `MailAddress` converts blanks in an after-validator, which runs after the length check rejects them), stop and report. Don't adjust the test or the validator. Every other `""` in the tests expects a rejection and should keep passing.

Whitespace-only strings (`" "`) will still pass. That's a held-out decision.

## F3. State the datetime rules in the JSON Schema

**File:** `src/onebigmap/contract/fields.py`; tests in `tests/contract/test_fields.py`

**Why:** The `AfterValidator` and `PlainSerializer` rules don't appear in `model_json_schema()`, which shows only `format: date-time`. A consumer of the exported schema can't see "UTC, whole seconds, ends in Z."

**Do:**
- Add a schema description to `UtcDatetime`, for example with `pydantic.Field(description=...)` inside the `Annotated`. Suggested text: "UTC, whole seconds, ending in Z (2026-09-30T19:04:11Z)".
- Don't change validation or serialization behavior.
- Add a test that the description appears in a model's JSON Schema.

## F4. Document the two datetime policies and report the offset

**File:** `src/onebigmap/contract/fields.py`, `_utc_whole_seconds`; tests in `tests/contract/test_fields.py`

**Why:** The validator rejects non-UTC offsets but silently truncates sub-seconds. That split is deliberate, and the code should say so. The offset error also doesn't say what it received.

**Do:**
- Add this comment above the function:

  ```python
  # Two deliberate policies: a non-UTC offset is rejected, because it signals a
  # caller bug; sub-second precision is truncated, because the contract stores
  # whole seconds and dropping it loses nothing a reader needs.
  ```

- Include the received offset in the error: `f"datetime must be UTC, got offset {value:%:z}"`. Use `%:z` (Python 3.12+), not `str(offset)`, because a `timedelta` of −7 hours prints as `-1 day, 17:00:00`.
- Add or extend a test: a datetime at UTC−7 raises `ValidationError`, and the message contains `-07:00`.

## F5. Warn about Verdict ordering

**File:** `src/onebigmap/contract/enums.py`

**Why:** Comparisons between `StrEnum` members are string comparisons, so `sorted()`, `min()`, `max()` and `<` are alphabetical. Nothing in the code does this today (C1): `worst_of` ranks with the `RANKED_VERDICTS` tuple in `dossier.py`. The docstring is the guard against a later leg writing `max(verdicts)`.

**Do:** Add to the `Verdict` docstring: "Iterate with `list(Verdict)` for spec order. `sorted()`, `min()`, `max()` and `<` compare the string values alphabetically. For a worst-first ranking, use `RANKED_VERDICTS` in `dossier.py`." Don't change any code in this pass.

## F6. Rename `Unit.M` to `Unit.METERS`

**File:** `src/onebigmap/contract/enums.py`; references in `formats.py:15-22` and `tests/contract/test_formats.py`

**Why:** The spec names unit values only, never member names (C7), so the rename doesn't touch the spec.

**Do:** Rename the member, keep the value `"m"`, and update every reference.

## F7. Normalize float subclasses before formatting

**File:** `src/onebigmap/contract/formats.py`, `format_number`

**Why:** Layers render rule text before they build the `LayerAnswer`, so a value computed with NumPy reaches `format_number` raw (C4). `np.float64` subclasses `float`, so it passes the type check. Since NumPy 2.0, its `repr` is `"np.float64(1.25)"`, and `Decimal` raises `InvalidOperation` on that string. NumPy isn't installed yet. It arrives with rasterio for the slope layer, and this fix is ready for it.

**Do:** Before the `Decimal(repr(value))` line, add:

```python
if isinstance(value, float):
    value = float(value)  # np.float64 subclasses float, but its NumPy 2 repr isn't a number
```

Leave `np.float32` and `np.int64` rejected with `TypeError`. They aren't subclasses of `float` or `int`, and how to handle them is a held-out decision.

## F8. Test that every Unit has a number format

**File:** `tests/contract/test_formats.py`

**Do:**

```python
def test_every_unit_has_a_number_format():
    assert set(Unit) <= _DECIMALS.keys()
```

Importing the private `_DECIMALS` in this test is fine.

## F9. Rounding edge cases

**File:** `tests/contract/test_formats.py`

**Do:** Add whichever of these are missing, as a parametrized test:

| Call | Expected | Catches |
|---|---|---|
| `format_number(0.15, Unit.ACRES)` | `"0.2"` | Binary storage (`format` gives `0.1`) |
| `format_number(2.25, Unit.ACRES)` | `"2.3"` | Banker's rounding (`format` gives `2.2`) |
| `format_number(-2.25, Unit.ACRES)` | `"-2.3"` | Half away from zero, not toward +∞ |
| `format_number(-0.04, Unit.ACRES)` | `"0.0"` | Negative zero |
| `format_number(2.5, Unit.USD_PER_ACRE)` | `"3"` | `round(2.5)` gives `2` |
| `format_number(True, Unit.ACRES)` | `TypeError` | `bool` is an `int` |

These cases avoid `Unit.USD` and `Unit.COUNT` on purpose, because a pending decision may remove those members.

Put the NumPy case in its own test that starts with `np = pytest.importorskip("numpy")`. It will skip until NumPy is installed.

| Call | Expected | Catches |
|---|---|---|
| `format_number(np.float64(1.25), Unit.ACRES)` | `"1.3"` | NumPy 2 repr (F7) |

## F10. Test the cross-county APN collision

**File:** `tests/contract/test_dossier.py` (reuse the fixtures in `tests/contract/conftest.py`)

**Why:** The parcel key is the pair `(county_fips, apn_normalized)` because an APN collides across counties. Every multi-parcel test varies the APN within `04013`, so nothing tests the collision the pair exists for (C3).

**Do:**
- Build one Dossier with parcels `("04013", "50385011")` and `("04021", "50385011")` and an answer for each. Assert that it validates and keeps both.
- Assert that an answer for `("04021", "50385011")` doesn't satisfy the `04013` parcel: changing only the county on one answer must fail the answer-to-parcel check.
- If the Dossier model can't hold two counties, stop and report.
