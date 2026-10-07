import json
from datetime import date

import pytest
from pydantic import ValidationError

from onebigmap.contract.answer import LayerAnswer
from onebigmap.contract.enums import Verdict
from onebigmap.contract.parcel import ParcelId


def load(record: dict) -> LayerAnswer:
    return LayerAnswer.model_validate_json(json.dumps(record))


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


def no_value(record: dict, verdict: str) -> dict:
    record.update(verdict=verdict, value=None, units=None, statistic=None, rule=None)
    return record


def test_the_spec_example_round_trips(answer_json):
    dumped = load(answer_json).model_dump_json()
    assert json.loads(dumped) == answer_json


@pytest.mark.parametrize(
    "changes",
    [
        {"value": "BLM", "statistic": "categorical", "units": None},
        # A null value under pass keeps the fixture's rule, which no_value() would null.
        {"value": None, "statistic": None, "units": None},
        no_value({}, "unknown"),
        no_value({}, "not_evaluated"),
        no_value({}, "not_applicable"),
        no_value({}, "unavailable")
        | {
            "method": "request failed: ReadTimeout",
            "caveats": ["slope: the elevation service timed out"],
        },
    ],
    ids=[
        "categorical",
        "null-value-under-pass",
        "unknown",
        "not_evaluated",
        "not_applicable",
        "unavailable",
    ],
)
def test_each_kind_of_record_round_trips(answer_json, changes):
    # As JSON text, and as the Python objects model_dump() hands back.
    answer_json.update(changes)
    answer = load(answer_json)
    assert json.loads(answer.model_dump_json()) == answer_json
    assert LayerAnswer.model_validate(answer.model_dump()) == answer


def test_parcel_id_serializes_as_a_pair(answer_json):
    answer = load(answer_json)
    assert answer.parcel_id == ParcelId("04013", "50385011")
    assert '"parcel_id":["04013","50385011"]' in answer.model_dump_json()


def test_an_int_stays_an_int(answer_json):
    answer = load(answer_json)
    assert type(answer.resolution_m) is int
    assert '"resolution_m":10,' in answer.model_dump_json()


def test_an_int_positional_error_stays_an_int(answer_json):
    answer_json.update(positional_error_m=30, positional_error_basis="assumed")
    answer = load(answer_json)
    assert type(answer.positional_error_m) is int
    assert '"positional_error_m":30,' in answer.model_dump_json()


def test_every_key_is_required(answer_json):
    for key in answer_json:
        record = dict(answer_json)
        del record[key]
        rejects(record, "Field required")


def test_unknown_keys_are_rejected(answer_json):
    answer_json["confidence"] = 0.9
    rejects(answer_json, "Extra inputs")


def test_the_model_is_frozen(answer_json):
    """Pydantic raises ValidationError, not AttributeError, on assignment to a frozen
    model."""
    answer = load(answer_json)
    with pytest.raises(ValidationError):
        answer.stale = True


# value: a number, string or null, kept as given. Never a bool.


@pytest.mark.parametrize("flag", [True, False])
def test_a_bool_value_is_rejected(answer_json, flag):
    # True is an int in Python; strict types still keep it out of int and float.
    answer_json.update(value=flag, units=None, statistic="categorical")
    rejects_at(answer_json, "value")


def test_a_numeric_string_stays_a_string(answer_json):
    answer_json.update(value="2.3", units=None, statistic="categorical")
    assert load(answer_json).value == "2.3"


@pytest.mark.parametrize("value", [[2.3], {"mean": 2.3}, ""])
def test_value_rejects_other_shapes(answer_json, value):
    answer_json["value"] = value
    rejects_at(answer_json, "value")


@pytest.mark.parametrize(
    "changes",
    [
        {"verdict": "unknown"},
        # With its method and a caveat, so that the value is the only thing wrong.
        {
            "verdict": "unavailable",
            "method": "request failed: ReadTimeout",
            "caveats": ["slope: the elevation service timed out"],
        },
        {"verdict": "not_evaluated"},
        {"verdict": "not_applicable"},
    ],
    ids=["unknown", "unavailable", "not_evaluated", "not_applicable"],
)
def test_value_is_null_for_the_no_value_verdicts(answer_json, changes):
    answer_json.update(changes, rule=None)
    rejects(answer_json, "null value")


def test_info_may_carry_a_value(answer_json):
    answer_json.update(verdict="info", rule=None)
    assert load(answer_json).verdict is Verdict.INFO


# value, statistic and units: a number has a numeric statistic and units; a string is
# categorical with null units; null has both null.


@pytest.mark.parametrize(
    ("value", "statistic", "units"),
    [
        (2.3, "mean", "percent"),
        (1494.96, "median", "usd_per_acre"),
        (0.0, "min", "m"),
        (640, "sum", "acres"),
        (0.03, "fraction", "fraction"),
        ("BLM", "categorical", None),
        # A proximity layer that found nothing. (See
        # docs/field-guide.md#layer-answers-verdicts-units-positional-error.)
        (None, None, None),
    ],
)
def test_the_specs_pairs_are_accepted(answer_json, value, statistic, units):
    answer_json.update(value=value, statistic=statistic, units=units)
    assert load(answer_json).statistic == statistic


# The nonsense combinations the review found passing (check C2), and their kin.
@pytest.mark.parametrize(
    ("value", "statistic", "units", "match"),
    [
        (2.3, "categorical", "percent", "number value has a statistic"),
        ("AE", "mean", None, "string value has the statistic categorical"),
        ("AE", "fraction", "fraction", "string value has the statistic categorical"),
        (2.3, "mean", None, "number value has units"),
        (2.3, None, "percent", "number value has a statistic"),
        ("AE", "categorical", "percent", "string value has null units"),
        (None, "mean", None, "null value"),
        (None, None, "m", "null value"),
    ],
)
def test_nonsense_combinations_are_rejected(answer_json, value, statistic, units, match):
    answer_json.update(value=value, statistic=statistic, units=units)
    rejects(answer_json, match)



def test_a_numeric_value_needs_units(answer_json):
    answer_json["units"] = None
    rejects(answer_json, "number value has units")


def test_a_string_value_takes_no_units(answer_json):
    answer_json.update(value="AE", units="percent", statistic="categorical")
    rejects(answer_json, "string value has null units")


def test_a_null_value_takes_no_units(answer_json):
    answer_json.update(value=None, statistic=None)
    rejects(answer_json, "null value has a null statistic and null units")


@pytest.mark.parametrize("units", ["kV", "metres", "PERCENT", "usd", "count"])
def test_units_outside_the_list_are_rejected(answer_json, units):
    answer_json["units"] = units
    rejects_at(answer_json, "units")


# value lies inside its unit's range: a fraction from 0 to 1, the others not negative


@pytest.mark.parametrize(
    ("value", "statistic", "units", "match"),
    [
        (-0.1, "mean", "percent", "is not negative"),
        (-0.1, "fraction", "fraction", "is not negative"),
        (-1, "min", "m", "is not negative"),
        (-40, "sum", "acres", "is not negative"),
        (-1, "median", "usd_per_acre", "is not negative"),
        (1.5, "fraction", "fraction", "is at most 1"),
    ],
)
def test_a_value_outside_its_units_range_is_rejected(
    answer_json, value, statistic, units, match
):
    answer_json.update(value=value, statistic=statistic, units=units)
    rejects(answer_json, match)


@pytest.mark.parametrize(
    ("value", "statistic", "units"),
    [
        (0, "fraction", "fraction"),
        (1, "fraction", "fraction"),
        (1.0, "fraction", "fraction"),
        (250.0, "mean", "percent"),  # ground steeper than 45°
        (-0.0, "min", "m"),  # zero
    ],
)
def test_the_edges_of_a_units_range_are_accepted(answer_json, value, statistic, units):
    answer_json.update(value=value, statistic=statistic, units=units)
    assert load(answer_json).value == value


# statistic is null exactly when value is null


@pytest.mark.parametrize("statistic", ["max", "count", "boolean"])
def test_dropped_statistics_are_rejected(answer_json, statistic):
    answer_json["statistic"] = statistic
    rejects_at(answer_json, "statistic")


def test_a_value_needs_a_statistic(answer_json):
    answer_json["statistic"] = None
    rejects(answer_json, "number value has a statistic")


def test_a_null_value_takes_no_statistic(answer_json):
    answer_json.update(value=None, units=None)
    rejects(answer_json, "null value has a null statistic and null units")


# positional error and its basis are both null or both set


def test_a_positional_error_needs_a_basis(answer_json):
    answer_json["positional_error_m"] = 12.2
    rejects(answer_json, "null exactly when positional_error_m is null")


def test_a_basis_needs_a_positional_error(answer_json):
    answer_json["positional_error_basis"] = "assumed"
    rejects(answer_json, "null exactly when positional_error_m is null")


@pytest.mark.parametrize("basis", ["published", "map_scale", "assumed"])
def test_a_positional_error_with_its_basis_is_accepted(answer_json, basis):
    answer_json.update(positional_error_m=12.2, positional_error_basis=basis)
    answer = load(answer_json)
    assert answer.positional_error_m == 12.2
    assert answer.positional_error_basis == basis


def test_a_basis_outside_the_list_is_rejected(answer_json):
    answer_json.update(positional_error_m=12.2, positional_error_basis="surveyed")
    rejects_at(answer_json, "positional_error_basis")


# resolution_m and positional_error_m are greater than 0 when present


@pytest.mark.parametrize("resolution_m", [0, -10, -0.0])
def test_resolution_is_greater_than_zero(answer_json, resolution_m):
    answer_json["resolution_m"] = resolution_m
    rejects_at(answer_json, "resolution_m")


def test_a_resolution_under_a_metre_is_accepted(answer_json):
    answer_json["resolution_m"] = 0.5
    assert load(answer_json).resolution_m == 0.5


@pytest.mark.parametrize("positional_error_m", [0, -5])
def test_a_positional_error_is_greater_than_zero(answer_json, positional_error_m):
    # With a basis, so that the number is the only thing wrong.
    answer_json.update(
        positional_error_m=positional_error_m, positional_error_basis="assumed"
    )
    rejects_at(answer_json, "positional_error_m")


@pytest.mark.parametrize("key", ["resolution_m", "positional_error_m"])
def test_the_bound_appears_in_the_json_schema(key):
    # JSON Schema says "greater than" as exclusiveMinimum. A bound on the int | float
    # union as a whole comes out as "gt", which JSON Schema doesn't know.
    schema = LayerAnswer.model_json_schema()["properties"][key]
    assert schema["anyOf"] == [
        {"exclusiveMinimum": 0, "type": "integer"},
        {"exclusiveMinimum": 0, "type": "number"},
        {"type": "null"},
    ]


# stale only with from_cache


def test_stale_needs_from_cache(answer_json):
    answer_json["stale"] = True
    rejects(answer_json, "stale answer is served from the cache")


def test_stale_from_cache_is_accepted(answer_json):
    answer_json.update(stale=True, from_cache=True)
    assert load(answer_json).stale


def test_a_cache_hit_that_is_not_stale_is_accepted(answer_json):
    answer_json["from_cache"] = True
    answer = load(answer_json)
    assert answer.from_cache is True
    assert answer.stale is False


# rule: present for pass, flag and fail; null for info, unavailable, not_evaluated and
# not_applicable; either for unknown

# A rule to give a record after no_value() has nulled its own.
SLOPE_RULE = "mean_slope_pct 2.3 <= pass_max_pct 5.0"


@pytest.mark.parametrize("verdict", ["pass", "flag", "fail"])
def test_pass_flag_and_fail_need_a_rule(answer_json, verdict):
    answer_json.update(verdict=verdict, rule=None)
    rejects(answer_json, "carry a rule")


def test_info_takes_no_rule(answer_json):
    answer_json["verdict"] = "info"
    rejects(answer_json, "have a null rule")


@pytest.mark.parametrize("verdict", ["not_evaluated", "not_applicable"])
def test_not_evaluated_and_not_applicable_take_no_rule(answer_json, verdict):
    no_value(answer_json, verdict)
    answer_json["rule"] = SLOPE_RULE
    rejects(answer_json, "have a null rule")


def test_unavailable_takes_no_rule(answer_json):
    no_value(answer_json, "unavailable")
    # With its method and a caveat, so that the rule is the only thing wrong.
    answer_json.update(
        rule=SLOPE_RULE,
        method="request failed: ReadTimeout",
        caveats=["slope: the elevation service timed out"],
    )
    rejects(answer_json, "have a null rule")


@pytest.mark.parametrize(
    "rule", [SLOPE_RULE, None], ids=["with-a-rule", "without-a-rule"]
)
def test_unknown_takes_a_rule_or_none(answer_json, rule):
    no_value(answer_json, "unknown")
    answer_json["rule"] = rule
    assert load(answer_json).rule == rule


def test_a_null_value_under_pass_keeps_its_rule(answer_json):
    # A proximity layer that finds nothing within its search radius still passes or
    # fails, and its rule states the bound.
    rule = "flagged_flowline_distance_m > search_radius_m 1000.0 >= 0"
    answer_json.update(value=None, statistic=None, units=None, rule=rule)
    answer = load(answer_json)
    assert answer.verdict is Verdict.PASS
    assert answer.rule == rule


# unavailable


def test_unavailable_with_its_method_and_a_caveat_is_accepted(answer_json):
    no_value(answer_json, "unavailable")
    answer_json.update(
        method="request failed: ReadTimeout",
        caveats=["slope: the elevation service timed out"],
    )
    assert load(answer_json).verdict is Verdict.UNAVAILABLE


@pytest.mark.parametrize(
    "method",
    [
        "request failed: ",
        "request failed:ReadTimeout",
        "Request failed: ReadTimeout",
        "request failed: read timed out",
        "timeout",
        "request failed: ReadTimeout('')",
        "request failed: 'features'",
        "request failed: 503",
        "request failed: httpx.ReadTimeout",
    ],
)
def test_unavailable_needs_the_method_format(answer_json, method):
    no_value(answer_json, "unavailable")
    answer_json.update(method=method, caveats=["slope: the request failed"])
    rejects(answer_json, "answer's method is 'request failed")


@pytest.mark.parametrize("error_class", ["SourceUnavailable", "TimeoutError"])
def test_unavailable_names_the_exception_class(answer_json, error_class):
    no_value(answer_json, "unavailable")
    answer_json.update(
        method=f"request failed: {error_class}",
        caveats=["slope: the request failed"],
    )
    assert load(answer_json).method == f"request failed: {error_class}"


def test_unavailable_needs_a_caveat(answer_json):
    no_value(answer_json, "unavailable")
    answer_json.update(method="request failed: ReadTimeout", caveats=[])
    rejects(answer_json, "caveat describing the failure")


@pytest.mark.parametrize("stale", [False, True], ids=["fresh", "stale"])
def test_unavailable_is_never_served_from_the_cache(answer_json, stale):
    no_value(answer_json, "unavailable")
    answer_json.update(
        method="request failed: ReadTimeout",
        caveats=["slope: the elevation service timed out"],
        from_cache=True,
        stale=stale,
    )
    rejects(answer_json, "never served from the cache")


# Conventions and types


@pytest.mark.parametrize("blank", ["", "   "])
@pytest.mark.parametrize(
    "key", ["layer", "question", "value", "rule", "source", "method"]
)
def test_blank_strings_are_rejected(answer_json, key, blank):
    answer_json[key] = blank
    rejects_at(answer_json, key)


@pytest.mark.parametrize("blank", ["", "   "])
def test_a_blank_categorical_value_is_rejected(answer_json, blank):
    # Otherwise a valid categorical answer, so only the blank rule can reject it.
    answer_json.update(value=blank, statistic="categorical", units=None)
    rejects_at(answer_json, "value")


@pytest.mark.parametrize(
    "layer", ["Slope", "owner portfolio", "owner-portfolio-", "slope@1", "flood\n"]
)
def test_layer_is_a_registry_key(answer_json, layer):
    answer_json["layer"] = layer
    rejects_at(answer_json, "layer")


@pytest.mark.parametrize("layer", ["owner_portfolio", "land_status", "slope"])
def test_registry_keys_are_accepted(answer_json, layer):
    answer_json["layer"] = layer
    assert load(answer_json).layer == layer


@pytest.mark.parametrize("layer_version", ["", "slope@1", "1."])
def test_layer_version_is_the_version_half(answer_json, layer_version):
    answer_json["layer_version"] = layer_version
    rejects_at(answer_json, "layer_version")


@pytest.mark.parametrize("blank", ["", "   "])
def test_a_blank_caveat_is_rejected(answer_json, blank):
    answer_json["caveats"] = [blank]
    rejects_at(answer_json, "caveats")


def test_detail_extras_are_free_form(answer_json):
    answer_json["detail"]["note"] = ""
    answer_json["detail"]["spaces"] = "   "
    answer_json["detail"]["nested"] = {"a": [1, None, "x"]}
    answer = load(answer_json)
    assert answer.detail["note"] == ""
    assert answer.detail["spaces"] == "   "


# detail holds JSON values only. A layer that hands it a NumPy scalar or a date fails
# when the answer is built, not later at serialization in the cache or the response.


def built_with_detail(answer_json: dict, detail: dict) -> LayerAnswer:
    # These values can't be written as JSON, so the record goes in through Python.
    record = load(answer_json).model_dump()
    return LayerAnswer.model_validate({**record, "detail": detail})


@pytest.mark.parametrize(
    "value",
    [
        date(2022, 6, 1),
        {"sale_date": date(2022, 6, 1)},
        float("nan"),
        float("inf"),
    ],
    ids=["date", "nested-date", "nan", "inf"],
)
def test_detail_rejects_a_non_json_value(answer_json, value):
    with pytest.raises(ValidationError) as caught:
        built_with_detail(answer_json, {"x": value})
    assert {error["loc"][0] for error in caught.value.errors()} == {"detail"}


@pytest.mark.parametrize("name", ["float32", "int64"])
def test_detail_rejects_a_numpy_scalar(answer_json, name):
    np = pytest.importorskip("numpy")
    with pytest.raises(ValidationError) as caught:
        built_with_detail(answer_json, {"x": getattr(np, name)(5)})
    assert {error["loc"][0] for error in caught.value.errors()} == {"detail"}


@pytest.mark.parametrize("token", ["NaN", "Infinity", "-Infinity"])
@pytest.mark.parametrize(
    "shape",
    ['{{"x": {token}}}', '{{"x": {{"y": [1, {token}]}}}}'],
    ids=["top-level", "nested"],
)
def test_detail_rejects_a_non_finite_number_read_from_json(answer_json, token, shape):
    # Pydantic's JSON parser reads these tokens; JSON itself has no such values.
    text = json.dumps({**answer_json, "detail": "__DETAIL__"})
    text = text.replace('"__DETAIL__"', shape.format(token=token))
    with pytest.raises(ValidationError) as caught:
        LayerAnswer.model_validate_json(text)
    assert {error["loc"][0] for error in caught.value.errors()} == {"detail"}


def test_detail_takes_a_date_as_a_string(answer_json):
    answer = built_with_detail(answer_json, {"sale_date": "2022-06-01"})
    assert answer.detail["sale_date"] == "2022-06-01"


@pytest.mark.parametrize("flag", ["false", 0])
def test_from_cache_is_a_bool(answer_json, flag):
    answer_json["from_cache"] = flag
    rejects_at(answer_json, "from_cache")


def test_source_date_is_a_date(answer_json):
    answer_json["source_date"] = "2024-11-05"
    answer = load(answer_json)
    assert answer.source_date == date(2024, 11, 5)
    assert '"source_date":"2024-11-05"' in answer.model_dump_json()


@pytest.mark.parametrize(
    "source_date",
    ["2024-11-05T00:00:00Z", "11/05/2024", 1730764800000, "2024-13-01"],
)
def test_source_date_rejects_other_shapes(answer_json, source_date):
    answer_json["source_date"] = source_date
    rejects_at(answer_json, "source_date")


def test_fetched_at_must_be_utc(answer_json):
    answer_json["fetched_at"] = "2026-09-30T12:04:11-07:00"
    rejects(answer_json, "UTC")


def test_threshold_set_is_name_at_version(answer_json):
    answer_json["threshold_set"] = "solar-utility-scale"
    rejects_at(answer_json, "threshold_set")


def test_parcel_id_is_checked(answer_json):
    answer_json["parcel_id"] = ["4013", "503-85-011"]
    rejects_at(answer_json, "parcel_id")


def test_parcel_id_is_a_pair(answer_json):
    answer_json["parcel_id"] = ["04013", "50385011", "x"]
    rejects_at(answer_json, "parcel_id")


def test_verdict_outside_the_eight_is_rejected(answer_json):
    answer_json["verdict"] = "warn"
    rejects_at(answer_json, "verdict")


@pytest.mark.parametrize("key", ["value", "resolution_m", "positional_error_m"])
def test_a_non_finite_number_is_rejected(answer_json, key):
    # A layer builds its answer from Python objects, so this NaN goes in through
    # Python. The next test reads the same from JSON text.
    record = load(answer_json).model_dump()
    assert LayerAnswer.model_validate(record)
    record[key] = float("nan")
    with pytest.raises(ValidationError) as caught:
        LayerAnswer.model_validate(record)
    assert {error["loc"][0] for error in caught.value.errors()} == {key}


@pytest.mark.parametrize("token", ["NaN", "Infinity", "-Infinity", "1e400"])
@pytest.mark.parametrize("key", ["value", "resolution_m", "positional_error_m"])
def test_a_non_finite_number_read_from_json_is_rejected(answer_json, key, token):
    # json.dumps writes NaN and Infinity, and Pydantic's JSON parser reads them. 1e400
    # is valid JSON that overflows a float to infinity.
    # The basis is set so that a positional error has nothing else wrong with it.
    answer_json.update(positional_error_m=12.2, positional_error_basis="map_scale")
    text = json.dumps({**answer_json, key: "__NUMBER__"})
    text = text.replace('"__NUMBER__"', token)
    with pytest.raises(ValidationError) as caught:
        LayerAnswer.model_validate_json(text)
    assert {error["loc"][:1] for error in caught.value.errors()} == {(key,)}
