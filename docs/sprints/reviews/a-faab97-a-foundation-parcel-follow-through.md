## parcel.py review: follow-through (answers)

Answers to `r-faab97-a-foundation-parcel-follow-through.md`, 2026-10-05. The suite is 337
passed after these fixes (333 before). `parcel.py` is unchanged: every code change waits on
decision #1.

## parcel.py, test_parcel.py

### 1. Zero acres pass the contract (decide before leg c)
- [x] Confirm the spec divides by both acreages. It does: `overlap_fraction` is "Overlapping area ÷ parcel area" (Overlap keys), and `acreage_gap_fraction` is "the absolute acreage difference ÷ `assessor_acres`" (`ownership`, Documented keys). One nuance: `overlap_fraction` divides by the geometry's area in the measurement CRS, which is what `computed_acres` reports, not by the field itself.
- [x] Note the degenerate ring. Checked: a Polygon whose ring is four identical points validates.
- [ ] Decide: the spec edit making both acreages > 0. **Waiting on the maintainer.** Nothing is built.
- [ ] If yes: tell leg d's projection loader to find the unit by type (`isinstance(m, Unit)`), not by position. Not done, because it's conditional. Leg d's existing Watch says to read `FieldInfo.metadata` but not how to search it, so this sentence is worth adding either way.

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
- [ ] Decide. **Waiting on the maintainer.**
- [ ] If yes: `Field(gt=0)` beside `Unit.ACRES` on both fields, with tests that 0 is rejected for both and null still passes for `assessor_acres`. Not built.
- [ ] If yes: change `test_acreage_fields_declare_acres` to check that `Unit.ACRES` is among the metadata. Not built; it compares the whole list today, so `gt=0` will break it until this changes.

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
- [ ] Decide whether to commit it as a test. **Waiting on the maintainer.** My recommendation: yes. It's about 25 lines, it reads the five field tables from `docs/interface-spec.md`, and it would have caught any of this leg's spec edits that the models missed. The one cost is that a test reading a doc fails when the doc's table format changes.

### Already tracked
- [x] D10: the `name@version` grammar tests landed with the D10 follow-up (19f7c1d, 2334a66).

### docstrings to add to these tests
- [x] Added all eleven, worded as the review gives them, wrapped to fit: `test_county_fips_is_five_digits`, `test_apn_normalized_is_uppercase_letters_and_digits`, `test_last_sale_price_is_an_int`, `test_source_fetched_at_must_be_utc`, `test_a_redacted_owner_has_no_normalized_name`, `test_a_blank_owner_has_no_normalized_name`, `test_clockwise_rings_are_accepted`, `test_a_self_intersecting_ring_is_accepted`, `test_a_z_coordinate_is_rejected`, `test_swapped_axes_out_of_range_are_rejected`, `test_the_model_is_frozen`.

### I had this in my notes, did we do it already?
- [x] Yes: 4f2aad6, "contract: give the longitude bound a test of its own". `[-200.0, 33.4]` is rejected, and the test checks that the only error is on the longitude.
