## parcel.py review: follow-through (answers)

Answers to `r-faab97-a-foundation-parcel-follow-through.md`, 2026-10-05. The suite is 337
passed after these fixes (333 before). `parcel.py` was unchanged until decision #1.

**Update, 2026-10-05:** the maintainer decided #1 (yes) and #5 (add it). Both are built:
f80de8f for zero acres and `unit_of()`, and the spec-table test after it. The suite is 368 passed.

## parcel.py, test_parcel.py

### 1. Zero acres pass the contract (decide before leg c)
- [x] Confirm the spec divides by both acreages. It does: `overlap_fraction` is "Overlapping area ÷ parcel area" (Overlap keys), and `acreage_gap_fraction` is "the absolute acreage difference ÷ `assessor_acres`" (`ownership`, Documented keys). One nuance: `overlap_fraction` divides by the geometry's area in the measurement CRS, which is what `computed_acres` reports, not by the field itself.
- [x] Note the degenerate ring. Checked: a Polygon whose ring is four identical points validates.
- [x] Decide: yes, both acreages > 0 (maintainer, 2026-10-05). The spec's Parcel table says "Greater than 0" for `computed_acres` and "Greater than 0 when present" for `assessor_acres`. Parcel Rules gains: "A source record whose geometry has zero area is logged and skipped, like an APN mismatch. So `get_by_id` returns `None` for it, and the API answers 404."
- [x] If yes: leg d's units Watch now says "The projection loader gets units from `contract.unit_of()`, never by metadata position." `unit_of()` is new in `fields.py` and exported from `onebigmap.contract`: it finds the one `Unit` by `isinstance` in a field's metadata or a bare `Annotated` type's arguments, returns None without one, and raises on two. s-8df673 leg b's Watch: skip zero-area records with a log line, and don't fail the page.

### 2. Tick D3
- [x] Ticked the D3 follow-up in s-faab97.

### 3. The third owner rule belongs to the adapter
- [x] Added to s-8df673's Watch: "(leg b) Test that every fixture parcel's `owner_name_normalized` equals `normalize_owner(owner_name_raw)`…", with why the contract can't check it. I named [s-faab97-b] as the source of `normalize_owner`, since that's the leg that builds it.

### Already tracked
- [x] D6: this landed in 19f7c1d, before this review. `"   "` as `owner_name_raw` is now rejected; `test_blank_strings_are_rejected` covers it on all seven Parcel string fields.

## test_parcel.py review: follow-through

### 0. Tick what already landed
- [x] geojson follow-through #2, the Longitude-only test: landed in 4f2aad6 (`test_a_longitude_out_of_range_is_rejected_on_its_own`). There's no geojson review file in `docs/sprints/reviews/` to tick it in, so it's recorded here.
- [x] s-faab97 D3: ticked.
- [x] s-faab97 D6: ticked, after checking `answer.py` and `dossier.py`. Every free-text string is `NonEmptyStr`; `layer` and the Aggregate's keys are `LayerKey`, and `threshold_set` is `NameAtVersion`, both of which need content. `detail` is the only plain `str`, and it's exempt by design.

### 1. Decide zero acres
- [x] Decide: yes (maintainer, 2026-10-05).
- [x] `Field(gt=0)` beside `Unit.ACRES` on both fields. Tests: `0.0`, `0` and `-1.0` rejected on both; null still passes on `assessor_acres`; the four-identical-points ring with `computed_acres` 0 fails, with the only error on `computed_acres`.
- [x] `test_acreage_fields_declare_acres` checks `unit_of(field) is Unit.ACRES`. It broke on `gt=0`, as predicted, before the change. `test_every_float_field_declares_a_unit` uses `unit_of` too. `test_fields.py` tests `unit_of` with the unit declared before and after `Field(gt=0)`, on a nullable field, on a field with no unit, on the hidden `| None` form (None), on bare `Annotated` types, and with two units (raises).

### 2. The unit detector misses the mistake its own comment warns about
- [x] `test_every_float_field_declares_a_unit` finds floats from the JSON schema (`"type": "number"`, directly or inside `anyOf`). It has a docstring saying why.
  - Checked: in a scratch copy with `assessor_acres` written `Annotated[float, Unit.ACRES] | None`, the test fails.

### 3. last_sale_date has no test
- [x] Added `test_last_sale_date_is_a_date`, which rejects `"06/01/2022"`, `1654041600000` and `"2022-06-01T00:00:00Z"`, each with a readable id, and a docstring naming where each form comes from.
- [x] `test_computed_acres_rejects_a_string` became `test_acreage_rejects_a_string`, run for `computed_acres` and `assessor_acres`.

### 4. The omit test checks 2 of 10 defaults
- [x] `test_optional_fields_may_be_omitted` checks that all ten omitted fields read back as `None`. The field list moved to a module constant, `OPTIONAL`, and the test has a docstring saying why.
  - Checked: in a scratch copy with `zoning` defaulting to `""`, the test fails.

### 5. Is the spec-table check a committed test?
- [x] Ran `git grep --untracked -n 'interface-spec' -- ':/tests'`. No hit: the Landed note's table check ran once in a scratch script, and nothing in the suite guards against spec drift.
- [x] Decide: yes (maintainer, 2026-10-05). Added `tests/contract/test_spec_tables.py`. It reads the five field tables (Parcel, MailAddress, LayerAnswer, Dossier, Aggregate) and checks, per model: the JSON names match, including the Dossier's computed fields and not its input-only ones; a spec type with "or null" accepts None and one without doesn't; and the Parcel table's Required column matches the model. 11 tests. Checked against four drifted copies of the spec (a renamed field, `assessor_acres` made non-null, `zoning` made required, `stale` removed): each one fails.

### Already tracked
- [x] D10: the `name@version` grammar tests landed with the D10 follow-up (19f7c1d, 2334a66).

### docstrings to add to these tests
- [x] Added all eleven, worded as the review gives them, wrapped to fit: `test_county_fips_is_five_digits`, `test_apn_normalized_is_uppercase_letters_and_digits`, `test_last_sale_price_is_an_int`, `test_source_fetched_at_must_be_utc`, `test_a_redacted_owner_has_no_normalized_name`, `test_a_blank_owner_has_no_normalized_name`, `test_clockwise_rings_are_accepted`, `test_a_self_intersecting_ring_is_accepted`, `test_a_z_coordinate_is_rejected`, `test_swapped_axes_out_of_range_are_rejected`, `test_the_model_is_frozen`.

### I had this in my notes, did we do it already?
- [x] Yes: 4f2aad6, "contract: give the longitude bound a test of its own". `[-200.0, 33.4]` is rejected, and the test checks that the only error is on the longitude.
