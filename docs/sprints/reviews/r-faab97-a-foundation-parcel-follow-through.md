## parcel.py review: follow-through

## parcel.py, test_parcel.py

### 1. Zero acres pass the contract (decide before leg c)
- [ ] Confirm the spec divides by both acreages: overlap_fraction = overlap ÷ parcel area, and acreage_gap_fraction = gap ÷ assessor_acres.
- [ ] Note that a ring of four identical points passes geojson.py with area 0.0 (tested). The adapter maps LAND_SIZE 0 to null, so only a bug or a degenerate polygon reaches the contract.
- [ ] Decide: spec edit (both acreages > 0), then `Annotated[float, Field(gt=0), Unit.ACRES]` and `Annotated[float | None, Field(gt=0), Unit.ACRES]`. Tested: 0 rejected, null still accepted, unit kept.
- [ ] If you do: metadata becomes `[Gt(gt=0), Unit.ACRES]`, so tell leg d's projection loader to find the unit by type (isinstance), not by position.

### 2. Tick D3
- [ ] Tick the D3 follow-up in s-faab97. This file already annotates both acreages, with the unit outside the union.

### 3. The third owner rule belongs to the adapter
- [ ] Add to s-8df673's Watch: "(leg b) Test that every fixture parcel's owner_name_normalized equals normalize_owner(owner_name_raw)." The model validator enforces two of the spec's three owner rules (no normalized name when the owner is blank or redacted). The third needs leg b's function, which the contract doesn't import.

### Already tracked
- D6: "   " passes as owner_name_raw today, so the blank-owner rule misses it. The NonEmptyStr fix covers it.

## test_parcel.py review: follow-through

### 0. Tick what already landed
- [ ] geojson follow-through #2: tick the Longitude-only test (test_parcel.py:248)
- [ ] s-faab97 D3: tick it. Both acreages carry Unit.ACRES, with two tests
- [ ] s-faab97 D6: Parcel's part is in ("" and "   " rejected, " a " kept). Check answer.py and dossier.py before ticking it

### 1. Decide zero acres (carried from parcel.py #1, check before leg c)
- [ ] Decide: spec edit making both acreages > 0. My recommendation: yes; leg c divides by both
- [ ] If yes (agent): add Field(gt=0) beside Unit.ACRES on both fields; add tests that 0 is rejected for both and null still passes for assessor_acres
- [ ] If yes (agent): change test_acreage_fields_declare_acres to "Unit.ACRES is among the metadata". It compares the whole list today, so gt=0 breaks it

### 2. The unit detector misses the mistake its own comment warns about (check before leg d)
- [ ] (agent) In test_every_float_field_declares_a_unit, find floats from the JSON schema ("type": "number"), not from `info.annotation in (float, float | None)`
  - why: a field written `Annotated[float, Unit.METERS] | None` isn't detected as a float, so the test passes with the unit lost (tested). The JSON-schema version catches it (tested)

### 3. last_sale_date has no test (gap)
- [ ] (agent) Add a parametrized rejection test: "06/01/2022", 1654041600000, "2022-06-01T00:00:00Z"
  - why: those are Maricopa's raw SALE_DATE text, a DEED_DATE in epoch milliseconds, and a datetime. Strict mode already rejects all three (tested); this pins it
- [ ] (agent) Extend test_computed_acres_rejects_a_string to cover assessor_acres too

### 4. The omit test checks 2 of 10 defaults
- [ ] (agent) In test_optional_fields_may_be_omitted, assert that every omitted field is None
  - why: Pydantic doesn't validate defaults, so a default of "" would slip past the "null, never empty" rule (tested)

### 5. Is the spec-table check a committed test? (by hand)
- [ ] Run: git grep --untracked -n 'interface-spec' -- ':/tests'
  - expect: a test that parses the spec's tables. If there's no hit, the Landed note's script ran once and nothing guards against spec drift. Decide whether to commit it as a test.

### Already tracked
- D10: the name@version grammar tests belong to the D10 follow-up

### docstrings to add to these tests:
One-line docstrings for the tests a reader would misread:

Test	Docstring
test_county_fips_is_five_digits	"4013" is what Excel shows for 04013, "O4013" has a letter O, and the int 4013 is an unquoted YAML value or a careless parse.
test_apn_normalized_is_uppercase_letters_and_digits	Each case is a raw form. Raw forms belong in apn_raw; leg b normalizes them.
test_last_sale_price_is_an_int	True is here because Python's bool is an int. Strict mode refuses it.
test_source_fetched_at_must_be_utc	A datetime with no offset is naive: its zone is unknown, so the contract refuses to guess.
test_a_redacted_owner_has_no_normalized_name	The fixture keeps its normalized name, so flipping owner_redacted alone breaks the rule.
test_a_blank_owner_has_no_normalized_name	The fixture keeps its normalized name, so blanking the raw name leaves it with no source.
test_clockwise_rings_are_accepted, test_a_self_intersecting_ring_is_accepted	Accepted on purpose; the geometry module repairs it. (See docs/field-guide.md#geometry-geojson-crs84.)
test_a_z_coordinate_is_rejected	The first and last positions change together, so the ring stays closed and the open-ring rule can't fire instead.
test_swapped_axes_out_of_range_are_rejected	Catches a swap only west of 90°W. See [t-8d530b].
test_the_model_is_frozen	Pydantic raises ValidationError, not AttributeError, on assignment to a frozen model.

### I had this in my notes, did we do it already?

- [ ] add a test: lon out of range → NO TEST OF ITS OWN. test_projected_metres_are_rejected breaks lon and lat at once, so it would still pass if `Longitude` lost its bounds. Add `[-200.0, 33.4]` → rejected. (Checked: the model rejects it, on lon only.)