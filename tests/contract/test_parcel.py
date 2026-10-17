"""Contract tests for the Parcel object (interface spec, The Parcel object).

This file tests the contract only. Every test starts from the valid `parcel_json`
fixture in conftest.py, changes one thing, and checks that Parcel accepts or
rejects the result. Because the baseline is valid, any error comes from the one
change, though not always from the rule the test names. So each rejection test
says which error it expects: a phrase from its message, or the field it sits on.

Fetching and cleaning are tested elsewhere. Adapters ([s-8df673]) turn upstream
records into this shape, and leg b normalizes APNs and owner names. Here a
malformed value is rejected, not repaired. MailAddress is the one model that
normalizes, because the spec says so.

`load` reads a record the way production does, from JSON text with
`model_validate_json`. `rejects` asserts that loading raises an error whose message
holds a given phrase, and `rejects_at` that every error sits on one given field.
pytest runs only functions named test_*, so no helper here is a test.

The required and optional field lists restate the spec on purpose. A list read
from the model would pass whatever the model says.
"""

import json

import pytest
from pydantic import ValidationError

from onebigmap.contract.enums import Unit
from onebigmap.contract.fields import unit_of
from onebigmap.contract.parcel import MailAddress, Parcel, ParcelId


def load(record: dict) -> Parcel:
    return Parcel.model_validate_json(json.dumps(record))


# Pass a phrase from the message you expect, never a bare field name.
def rejects(record: dict, match: str) -> None:
    with pytest.raises(ValidationError, match=match):
        load(record)


def rejects_at(record: dict, field: str) -> None:
    # Every error is on `field`. loc[:1], not loc[0]: a cross-field error has an empty
    # loc, and [0] would raise IndexError in place of a clean failure.
    with pytest.raises(ValidationError) as caught:
        load(record)
    assert {error["loc"][:1] for error in caught.value.errors()} == {(field,)}


def test_a_valid_parcel_round_trips(parcel_json):
    parcel = load(parcel_json)
    assert json.loads(parcel.model_dump_json()) == parcel_json


def test_parcel_id_is_the_pair(parcel_json):
    parcel = load(parcel_json)
    assert parcel.parcel_id == ParcelId("04013", "50385011")
    assert parcel.parcel_id == ("04013", "50385011")


OPTIONAL = (
    "assessor_acres",
    "owner_name_raw",
    "owner_name_normalized",
    "mail_address",
    "jurisdiction",
    "zoning",
    "plss",
    "last_sale_date",
    "last_sale_price",
    "last_sale_deed_id",
)


def test_optional_fields_may_be_omitted(parcel_json):
    """Each omitted field reads back as null. Pydantic doesn't validate defaults, so a
    default of "" would otherwise slip past the "null, never empty" rule."""
    for key in OPTIONAL:
        del parcel_json[key]
    parcel = load(parcel_json)
    assert {key: getattr(parcel, key) for key in OPTIONAL} == dict.fromkeys(OPTIONAL)


@pytest.mark.parametrize(
    "key",
    [
        "county_fips",
        "apn_normalized",
        "apn_raw",
        "geometry",
        "computed_acres",
        "owner_norm_version",
        "owner_redacted",
        "source_name",
        "source_fetched_at",
    ],
)
def test_required_fields_are_required(parcel_json, key):
    del parcel_json[key]
    rejects(parcel_json, "Field required")


def test_unknown_keys_are_rejected(parcel_json):
    parcel_json["acreage"] = 640.0
    rejects(parcel_json, "Extra inputs")


# Parcel identity


@pytest.mark.parametrize("fips", ["4013", "040130", "O4013", 4013])
def test_county_fips_is_five_digits(parcel_json, fips):
    """"4013" is what Excel shows for 04013, "O4013" has a letter O, and the int 4013 is
    an unquoted YAML value or a careless parse."""
    parcel_json["county_fips"] = fips
    rejects_at(parcel_json, "county_fips")


@pytest.mark.parametrize("apn", ["503-85-011", "10109018a", "503 85 011", ""])
def test_apn_normalized_is_uppercase_letters_and_digits(parcel_json, apn):
    """Each case is a raw form. Raw forms belong in apn_raw; leg b normalizes them."""
    parcel_json["apn_normalized"] = apn
    rejects_at(parcel_json, "apn_normalized")


def test_apn_normalized_takes_a_split_letter(parcel_json):
    parcel_json["apn_normalized"] = "10109018A"
    assert load(parcel_json).apn_normalized == "10109018A"


# Conventions: absent values are null, never "" and never whitespace only


@pytest.mark.parametrize(
    "key",
    [
        "apn_raw",
        "owner_name_raw",
        "owner_name_normalized",
        "jurisdiction",
        "zoning",
        "plss",
        "last_sale_deed_id",
    ],
)
@pytest.mark.parametrize("blank", ["", "   "])
def test_blank_strings_are_rejected(parcel_json, key, blank):
    parcel_json[key] = blank
    rejects_at(parcel_json, key)


def test_owner_name_raw_keeps_its_spacing(parcel_json):
    # "Unmodified": a name with content is never stripped.
    parcel_json["owner_name_raw"] = " DOUGLAS RANCH LAND COMPANY LLC "
    assert load(parcel_json).owner_name_raw == " DOUGLAS RANCH LAND COMPANY LLC "


def test_source_fetched_at_must_be_utc(parcel_json):
    """A datetime with no offset is naive: its zone is unknown, so the contract refuses
    to guess."""
    parcel_json["source_fetched_at"] = "2026-09-30T19:04:11"
    rejects(parcel_json, "naive")


# Types stay what the spec says they are


def test_owner_redacted_is_a_bool_not_a_string(parcel_json):
    parcel_json["owner_redacted"] = "false"
    rejects_at(parcel_json, "owner_redacted")


@pytest.mark.parametrize("price", [1500000.5, "1500000", True])
def test_last_sale_price_is_an_int(parcel_json, price):
    """True is here because Python's bool is an int. Strict mode refuses it."""
    parcel_json["last_sale_price"] = price
    rejects_at(parcel_json, "last_sale_price")


@pytest.mark.parametrize("key", ["computed_acres", "assessor_acres"])
def test_acreage_rejects_a_string(parcel_json, key):
    parcel_json[key] = "640.48"
    rejects_at(parcel_json, key)


@pytest.mark.parametrize(
    "value",
    ["06/01/2022", 1654041600000, "2022-06-01T00:00:00Z"],
    ids=["sale-date-text", "epoch-milliseconds", "datetime"],
)
def test_last_sale_date_is_a_date(parcel_json, value):
    """Maricopa's raw SALE_DATE text, a DEED_DATE in epoch milliseconds, and a datetime.
    The adapter converts each to YYYY-MM-DD; the contract takes only that."""
    parcel_json["last_sale_date"] = value
    rejects_at(parcel_json, "last_sale_date")


@pytest.mark.parametrize("name", ["maricopa", "Maricopa@1"])
def test_source_name_is_name_at_version(parcel_json, name):
    parcel_json["source_name"] = name
    rejects_at(parcel_json, "source_name")


def test_owner_norm_version_is_name_at_version(parcel_json):
    parcel_json["owner_norm_version"] = "1"
    rejects_at(parcel_json, "owner_norm_version")


# Owners


def test_a_redacted_owner_has_no_normalized_name(parcel_json):
    """The fixture keeps its normalized name, so flipping owner_redacted alone breaks the
    rule."""
    parcel_json["owner_redacted"] = True
    rejects(parcel_json, "redacted")


def test_a_blank_owner_has_no_normalized_name(parcel_json):
    """The fixture keeps its normalized name, so blanking the raw name leaves it with no
    source."""
    parcel_json["owner_name_raw"] = None
    rejects(parcel_json, "blank")


def test_a_redacted_owner_may_keep_its_raw_text(parcel_json):
    parcel_json["owner_redacted"] = True
    parcel_json["owner_name_raw"] = "REDACTED"
    parcel_json["owner_name_normalized"] = None
    assert load(parcel_json).owner_name_normalized is None


# Geometry: GeoJSON Polygon or MultiPolygon, CRS84, 2D


def test_multipolygon_is_accepted(parcel_json):
    ring = parcel_json["geometry"]["coordinates"][0]
    parcel_json["geometry"] = {"type": "MultiPolygon", "coordinates": [[ring], [ring]]}
    assert load(parcel_json).geometry.type == "MultiPolygon"


def test_integer_coordinates_are_accepted(parcel_json):
    parcel_json["geometry"]["coordinates"] = [
        [[-112, 33], [-111, 33], [-111, 34], [-112, 33]]
    ]
    assert load(parcel_json).geometry.coordinates[0][0] == (-112.0, 33.0)


def test_clockwise_rings_are_accepted(parcel_json):
    """Accepted on purpose; the geometry module repairs it. (See
    docs/field-guide.md#geometry-geojson-crs84.)"""
    parcel_json["geometry"]["coordinates"] = [
        list(reversed(parcel_json["geometry"]["coordinates"][0]))
    ]
    load(parcel_json)


def test_a_self_intersecting_ring_is_accepted(parcel_json):
    """Accepted on purpose; the geometry module repairs it. (See
    docs/field-guide.md#geometry-geojson-crs84.)"""
    bowtie = [[-112.6, 33.4], [-112.59, 33.41], [-112.59, 33.4], [-112.6, 33.41], [-112.6, 33.4]]
    parcel_json["geometry"]["coordinates"] = [bowtie]
    load(parcel_json)


@pytest.mark.parametrize(
    "geometry",
    [
        {"type": "Point", "coordinates": [-112.6, 33.4]},
        {"type": "LineString", "coordinates": [[-112.6, 33.4], [-112.5, 33.4]]},
        {"type": "Polygon", "coordinates": []},
        {"type": "MultiPolygon", "coordinates": []},
        {"type": "MultiPolygon", "coordinates": [[]]},
        # A polygon's coordinates under another type, so only the type tag rejects it.
        {"type": "Point", "coordinates": [[[-112, 33], [-111, 33], [-111, 34], [-112, 33]]]},
    ],
    ids=[
        "point", "linestring", "polygon-no-rings", "multi-no-polygons", "multi-empty-polygon",
        "point-with-polygon-coordinates",
    ],
)
def test_other_geometries_are_rejected(parcel_json, geometry):
    parcel_json["geometry"] = geometry
    rejects_at(parcel_json, "geometry")


def test_a_z_coordinate_is_rejected(parcel_json):
    """The first and last positions change together, so the ring stays closed and the
    open-ring rule can't fire instead."""
    parcel_json["geometry"]["coordinates"][0][0] = [-112.60, 33.40, 300.0]
    parcel_json["geometry"]["coordinates"][0][-1] = [-112.60, 33.40, 300.0]
    rejects(parcel_json, "at most 2 items")


def test_an_open_ring_is_rejected(parcel_json):
    parcel_json["geometry"]["coordinates"][0][-1] = [-112.61, 33.40]
    rejects(parcel_json, "ring must end where it starts")


def test_a_ring_of_three_positions_is_rejected(parcel_json):
    parcel_json["geometry"]["coordinates"] = [[[-112.6, 33.4], [-112.5, 33.4], [-112.6, 33.4]]]
    rejects(parcel_json, "at least 4 items")


def test_projected_metres_are_rejected(parcel_json):
    # EPSG:26949 coordinates where CRS84 belongs.
    ring = [[213000.0, 270000.0], [214000.0, 270000.0], [214000.0, 271000.0], [213000.0, 270000.0]]
    parcel_json["geometry"]["coordinates"] = [ring]
    # One call per upper bound: this is the only test that goes past either one.
    rejects(parcel_json, "less than or equal to 180")
    rejects(parcel_json, "less than or equal to 90")


def test_swapped_axes_out_of_range_are_rejected(parcel_json):
    """Catches a swap only west of 90°W. See [t-8d530b]."""
    ring = [[33.4, -112.6], [33.4, -112.5], [33.5, -112.5], [33.4, -112.6]]
    parcel_json["geometry"]["coordinates"] = [ring]
    rejects(parcel_json, "greater than or equal to -90")


def test_a_longitude_out_of_range_is_rejected_on_its_own(parcel_json):
    # Only the longitude breaks its bound, so this fails if Longitude loses its bounds.
    # The swapped-axes test above breaks only latitude; projected metres break both.
    parcel_json["geometry"]["coordinates"][0][1] = [-200.0, 33.4]
    with pytest.raises(ValidationError) as caught:
        load(parcel_json)
    assert [error["loc"][-1] for error in caught.value.errors()] == [0]


# MailAddress


def test_mail_address_collapses_whitespace():
    address = MailAddress(line1="  100 W  EXAMPLE\tST\nAPT  4 ", city="PHOENIX")
    assert address.line1 == "100 W EXAMPLE ST APT 4"


def test_mail_address_changes_nothing_else():
    address = MailAddress(line1="100 w Example St.", care_of="c/o  Jane")
    assert address.line1 == "100 w Example St."
    assert address.care_of == "c/o Jane"


@pytest.mark.parametrize("blank", ["", "   ", "\t\n"])
def test_mail_address_turns_blank_into_null(blank):
    assert MailAddress(line2=blank, city="PHOENIX").line2 is None


def test_an_all_null_mail_address_is_null_on_the_parcel(parcel_json):
    parcel_json["mail_address"] = {"line1": " ", "city": "", "state": None}
    assert load(parcel_json).mail_address is None


def test_mail_address_rejects_unknown_keys(parcel_json):
    parcel_json["mail_address"]["zip"] = "85001"
    rejects(parcel_json, "Extra inputs")


def test_mail_address_rejects_a_number(parcel_json):
    parcel_json["mail_address"]["postal_code"] = 85001
    rejects_at(parcel_json, "mail_address")


def test_the_model_is_frozen(parcel_json):
    """Pydantic raises ValidationError, not AttributeError, on assignment to a frozen
    model."""
    parcel = load(parcel_json)
    with pytest.raises(ValidationError):
        parcel.apn_raw = "503-85-012"


# Units: a float field declares its unit in its metadata, where the projection loader
# reads it.


@pytest.mark.parametrize("field", ["computed_acres", "assessor_acres"])
def test_acreage_fields_declare_acres(field):
    """Found by unit_of, by type: the metadata also holds Gt(gt=0)."""
    assert unit_of(Parcel.model_fields[field]) is Unit.ACRES


def _is_a_number(schema: dict) -> bool:
    if schema.get("type") == "number":
        return True
    return any(_is_a_number(option) for option in schema.get("anyOf", []))


def test_every_float_field_declares_a_unit():
    """Floats are found from the JSON schema, not the annotation. A field written
    `Annotated[float, Unit.X] | None` has an annotation that isn't `float | None`, so an
    annotation check would skip it, and pass with its unit lost."""
    properties = Parcel.model_json_schema()["properties"]
    floats = [name for name, schema in properties.items() if _is_a_number(schema)]
    assert floats == ["computed_acres", "assessor_acres"]
    for name in floats:
        assert unit_of(Parcel.model_fields[name]) is not None, name


def test_the_unit_changes_nothing_on_the_wire(parcel_json):
    parcel = load(parcel_json)
    assert parcel.computed_acres == 640.48 and parcel.assessor_acres == 640.0
    assert json.loads(parcel.model_dump_json())["computed_acres"] == 640.48


# Acreage is a divisor (overlap_fraction, acreage_gap_fraction), so it's greater than 0.


@pytest.mark.parametrize("key", ["computed_acres", "assessor_acres"])
@pytest.mark.parametrize("acres", [0.0, 0, -1.0])
def test_acreage_is_greater_than_zero(parcel_json, key, acres):
    parcel_json[key] = acres
    rejects(parcel_json, "greater than 0")


def test_assessor_acres_may_still_be_null(parcel_json):
    parcel_json["assessor_acres"] = None
    assert load(parcel_json).assessor_acres is None


def test_a_zero_area_ring_fails_on_computed_acres(parcel_json):
    """Four identical points pass geojson.py's shape checks, and measure 0 acres. The
    adapter skips such a record; if one gets this far, computed_acres stops it."""
    parcel_json["geometry"]["coordinates"] = [[[-112.6, 33.4]] * 4]
    parcel_json["computed_acres"] = 0.0
    with pytest.raises(ValidationError) as caught:
        load(parcel_json)
    assert [error["loc"] for error in caught.value.errors()] == [("computed_acres",)]
