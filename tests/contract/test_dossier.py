import json

import pytest
from pydantic import ValidationError

from onebigmap.contract.answer import RULE_VERDICTS
from onebigmap.contract.dossier import (
    RANKED_VERDICTS,
    Dossier,
    count_verdicts,
    worst_of,
)
from onebigmap.contract.enums import Verdict

ALL_EIGHT = [
    "pass", "flag", "fail", "info", "unknown", "unavailable", "not_evaluated", "not_applicable"
]

# The seven fields a dossier stores. worst_verdict and verdict_counts are derived.
STORED_FIELDS = [
    "parcels", "answers", "threshold_set", "threshold_digest", "region_digest",
    "aggregate", "assembled_at",
]


def load(record: dict) -> Dossier:
    return Dossier.model_validate_json(json.dumps(record))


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


def stored_fields(dossier: Dossier) -> dict:
    """The seven stored fields as Python objects, for building a Dossier without JSON."""
    return {name: getattr(dossier, name) for name in STORED_FIELDS}


def stub(answer_json: dict, layer: str) -> dict:
    """A not_evaluated answer, the shape leg e's stubs return."""
    return {
        **answer_json,
        "layer": layer,
        "value": None,
        "units": None,
        "statistic": None,
        "verdict": "not_evaluated",
        "threshold_set": None,
        "rule": None,
        "source": "none",
        "method": "not evaluated in this build",
        "detail": {},
    }


def flagged(answer_json: dict, layer: str) -> dict:
    return {**answer_json, "layer": layer, "verdict": "flag"}


@pytest.fixture
def dossier_json(parcel_json, answer_json) -> dict:
    return {
        "parcels": [parcel_json],
        "answers": [
            answer_json,
            flagged(answer_json, "flood"),
            stub(answer_json, "species"),
            stub(answer_json, "permits"),
        ],
        "threshold_set": "solar-utility-scale@0.4.0",
        "threshold_digest": "3f9a1c0b72de",
        "region_digest": "a41be8807c15",
        "aggregate": None,
        "assembled_at": "2026-09-30T19:04:12Z",
    }


# worst_of and count_verdicts


@pytest.mark.parametrize(
    ("verdicts", "worst"),
    [
        ([], None),
        (["info", "not_evaluated", "unknown", "unavailable", "not_applicable"], None),
        (["pass", "info"], "pass"),
        (["pass", "flag"], "flag"),
        (["pass", "fail", "flag"], "fail"),
        (["unavailable", "fail"], "fail"),
    ],
)
def test_worst_of_ranks_only_fail_flag_pass(verdicts, worst):
    assert worst_of(Verdict(v) for v in verdicts) == worst


def test_the_ranked_verdicts_are_the_ones_that_carry_a_rule():
    # dossier.py imports answer.py and not the other way, so each keeps its own three.
    assert set(RANKED_VERDICTS) == RULE_VERDICTS


def test_count_verdicts_lists_all_eight_in_order():
    assert list(count_verdicts([])) == ALL_EIGHT
    assert set(count_verdicts([]).values()) == {0}


def test_count_verdicts_counts():
    counts = count_verdicts([Verdict.PASS, Verdict.PASS, Verdict.FLAG])
    assert counts[Verdict.PASS] == 2 and counts[Verdict.FLAG] == 1 and counts[Verdict.FAIL] == 0


# Derived fields


def test_counts_and_worst_are_derived(dossier_json):
    dumped = json.loads(load(dossier_json).model_dump_json())
    assert dumped["worst_verdict"] == "flag"
    assert list(dumped["verdict_counts"]) == ALL_EIGHT
    assert dumped["verdict_counts"] == {
        "pass": 1, "flag": 1, "fail": 0, "info": 0,
        "unknown": 0, "unavailable": 0, "not_evaluated": 2, "not_applicable": 0,
    }


def test_no_ranked_answer_gives_a_null_worst_verdict(dossier_json):
    dossier_json["answers"] = dossier_json["answers"][2:]
    assert load(dossier_json).worst_verdict is None


def test_no_answers_gives_a_null_worst_verdict_and_eight_zeros(dossier_json):
    dossier_json["answers"] = []
    dossier = load(dossier_json)
    assert dossier.worst_verdict is None
    assert dossier.verdict_counts == dict.fromkeys(ALL_EIGHT, 0)


def test_the_summaries_pool_every_parcel(dossier_json, parcel_json, answer_json):
    # The only fail is the second parcel's, so a summary that reads one parcel misses it.
    second = {**parcel_json, "apn_normalized": "50385012", "apn_raw": "503-85-012"}
    dossier_json["parcels"].append(second)
    dossier_json["answers"].append(
        {**answer_json, "parcel_id": ["04013", "50385012"], "verdict": "fail"}
    )
    dossier = load(dossier_json)
    assert dossier.worst_verdict is Verdict.FAIL
    assert dossier.verdict_counts[Verdict.FAIL] == 1
    assert sum(dossier.verdict_counts.values()) == 5


def test_the_output_schema_names_the_three_ranked_verdicts():
    schema = Dossier.model_json_schema(mode="serialization")
    assert schema["properties"]["worst_verdict"]["anyOf"] == [
        {"enum": ["fail", "flag", "pass"], "type": "string"},
        {"type": "null"},
    ]


def test_every_schema_names_the_three_ranked_verdicts():
    # Wherever a schema describes a ranked verdict: the aggregate's value for each layer
    # and the dossier's own worst_verdict, on input and on output.
    ranked_or_null = [
        {"enum": ["fail", "flag", "pass"], "type": "string"},
        {"type": "null"},
    ]
    for mode in ("validation", "serialization"):
        schema = Dossier.model_json_schema(mode=mode)
        by_layer = schema["$defs"]["Aggregate"]["properties"]["worst_verdict_by_layer"]
        (per_layer,) = by_layer["patternProperties"].values()
        assert per_layer["anyOf"] == ranked_or_null, mode
        assert schema["properties"]["worst_verdict"]["anyOf"] == ranked_or_null, mode


def test_a_dumped_dossier_loads_back_unchanged(dossier_json):
    dumped = load(dossier_json).model_dump_json()
    assert load(json.loads(dumped)).model_dump_json() == dumped


def test_a_dumped_dossier_loads_back_equal(dossier_json):
    # The models compare equal, not only their JSON. A dump carries the two derived
    # keys, and loading them checks each one and stores nothing.
    dossier = load(dossier_json)
    assert Dossier.model_validate_json(dossier.model_dump_json()) == dossier
    assert Dossier.model_validate(dossier.model_dump()) == dossier


def test_derived_fields_given_in_agreement_are_accepted(dossier_json):
    dossier_json["worst_verdict"] = "flag"
    assert load(dossier_json).worst_verdict is Verdict.FLAG


def test_a_worst_verdict_that_disagrees_is_rejected(dossier_json):
    dossier_json["worst_verdict"] = "pass"
    rejects(dossier_json, "worst_verdict must equal")
    rejects_at(dossier_json, "worst_verdict")


def test_a_null_worst_verdict_that_disagrees_is_rejected(dossier_json):
    dossier_json["worst_verdict"] = None
    rejects(dossier_json, "worst_verdict must equal")


def test_input_only_fields_never_serialize(dossier_json):
    dossier_json["worst_verdict"] = "flag"
    dumped = json.loads(load(dossier_json).model_dump_json())
    assert not any(key.endswith("_given") for key in dumped)


def test_verdict_counts_that_disagree_are_rejected(dossier_json):
    dumped = json.loads(load(dossier_json).model_dump_json())
    dumped["verdict_counts"]["fail"] = 1
    rejects(dumped, "verdict_counts must equal")
    rejects_at(dumped, "verdict_counts")


def test_verdict_counts_missing_a_verdict_are_rejected(dossier_json):
    dumped = json.loads(load(dossier_json).model_dump_json())
    del dumped["verdict_counts"]["not_applicable"]
    rejects(dumped, "verdict_counts must equal")


def test_a_count_of_true_is_rejected(dossier_json):
    dumped = json.loads(load(dossier_json).model_dump_json())
    dumped["verdict_counts"]["pass"] = True
    rejects_at(dumped, "verdict_counts")


def test_a_broken_answer_is_the_only_error_reported(dossier_json):
    # With no valid answers to derive from, both input checks stand aside.
    dossier_json["answers"][0]["verdict"] = "nope"
    dossier_json["worst_verdict"] = "flag"
    dossier_json["verdict_counts"] = {}
    rejects_at(dossier_json, "answers")


def test_a_dossier_built_from_python_objects_derives_the_same(dossier_json):
    loaded = load(dossier_json)
    built = Dossier(**stored_fields(loaded))
    assert built.worst_verdict is Verdict.FLAG
    assert built.verdict_counts == loaded.verdict_counts


def test_a_worst_verdict_keyword_that_disagrees_is_rejected(dossier_json):
    fields = stored_fields(load(dossier_json))
    with pytest.raises(ValidationError, match="worst_verdict must equal"):
        Dossier(**fields, worst_verdict=Verdict.PASS)


# Answers fit the dossier


def test_at_least_one_parcel(dossier_json):
    dossier_json.update(parcels=[], answers=[])
    rejects_at(dossier_json, "parcels")


def test_an_answer_for_a_parcel_not_in_parcels_is_rejected(dossier_json):
    dossier_json["answers"][0]["parcel_id"] = ["04013", "50385012"]
    rejects(dossier_json, "not in parcels: county 04013, APN 50385012")


def test_two_answers_for_one_layer_on_one_parcel_are_rejected(dossier_json):
    dossier_json["answers"].append(dict(dossier_json["answers"][0]))
    message = "two answers for layer slope on one parcel: county 04013, APN 50385011"
    rejects(dossier_json, message)


def test_one_layer_may_answer_for_each_parcel(dossier_json, parcel_json, answer_json):
    second = {**parcel_json, "apn_normalized": "50385012", "apn_raw": "503-85-012"}
    dossier_json["parcels"].append(second)
    dossier_json["answers"].append({**answer_json, "parcel_id": ["04013", "50385012"]})
    assert len(load(dossier_json).answers) == 5


@pytest.fixture
def two_county_json(dossier_json, parcel_json, answer_json) -> dict:
    """One APN in two counties: the collision the (county, APN) pair exists for."""
    other_county = {**parcel_json, "county_fips": "04021"}
    dossier_json["parcels"].append(other_county)
    dossier_json["answers"].append({**answer_json, "parcel_id": ["04021", "50385011"]})
    return dossier_json


def test_parcels_in_two_counties_are_rejected(two_county_json):
    # The two parcels share an APN. A match on the county message, not the repeat
    # message, shows the model saw two parcels and not one parcel twice.
    rejects(two_county_json, "in one county, not 04013 and 04021")


def test_the_same_parcel_twice_is_rejected(dossier_json, parcel_json):
    dossier_json["parcels"].append(dict(parcel_json))
    rejects(dossier_json, "every parcel appears once in parcels")


def test_the_same_apn_in_another_county_is_not_the_parcel(dossier_json):
    # Only the county changes; the APN still matches the dossier's one parcel.
    dossier_json["answers"][0]["parcel_id"] = ["04021", "50385011"]
    rejects(dossier_json, "not in parcels")


def test_an_answer_from_another_threshold_set_is_rejected(dossier_json):
    dossier_json["answers"][0]["threshold_set"] = "solar-utility-scale@0.3.0"
    rejects(dossier_json, "read a different threshold_set")


def test_aggregate_is_null_for_one_parcel(dossier_json):
    dossier_json["aggregate"] = {
        "total_assessor_acres": 640.0,
        "total_computed_acres": 640.48,
        "distinct_owners": 1,
        "worst_verdict_by_layer": {"slope": "pass"},
    }
    rejects(dossier_json, "aggregate is null for a single parcel")


# Aggregate


@pytest.fixture
def two_parcel_json(dossier_json, parcel_json) -> dict:
    second = {**parcel_json, "apn_normalized": "50385012", "apn_raw": "503-85-012"}
    dossier_json["parcels"].append(second)
    return dossier_json


def aggregate(**changes) -> dict:
    return {
        "total_assessor_acres": None,
        "total_computed_acres": 1280.96,
        "distinct_owners": 1,
        "worst_verdict_by_layer": {"slope": "pass", "flood": "flag", "species": None},
        **changes,
    }


def test_aggregate_may_be_null_for_several_parcels(two_parcel_json):
    assert load(two_parcel_json).aggregate is None


def test_aggregate_for_several_parcels(two_parcel_json):
    two_parcel_json["aggregate"] = aggregate()
    assert load(two_parcel_json).aggregate.worst_verdict_by_layer["species"] is None


@pytest.mark.parametrize(
    "changes",
    [
        {"worst_verdict_by_layer": {"slope": "info"}},
        {"worst_verdict_by_layer": {"": "pass"}},
        {"worst_verdict_by_layer": {"Owner Portfolio": "pass"}},
        {"distinct_owners": -1},
        {"distinct_owners": 1.0},
        {"total_computed_acres": None},
        {"acres": 1.0},
    ],
    ids=["unranked-verdict", "empty-layer-key", "not-a-registry-key", "negative-owners", "float-owners",
         "null-computed-acres", "unknown-key"],
)
def test_aggregate_rules(two_parcel_json, changes):
    two_parcel_json["aggregate"] = aggregate(**changes)
    rejects_at(two_parcel_json, "aggregate")


def test_assembled_at_must_be_utc(dossier_json):
    dossier_json["assembled_at"] = "2026-09-30T19:04:12"
    rejects(dossier_json, "naive")


def test_the_dossiers_own_threshold_set_follows_the_grammar(dossier_json):
    # Only the two stubs stay. Their threshold_set is null, so no answer can disagree
    # with the dossier's, and the one error left is on the dossier's own field.
    dossier_json["answers"] = dossier_json["answers"][2:]
    dossier_json["threshold_set"] = "Solar Utility"
    rejects_at(dossier_json, "threshold_set")


# The two digests: 12 lowercase hex characters each


@pytest.mark.parametrize("key", ["threshold_digest", "region_digest"])
@pytest.mark.parametrize(
    "digest",
    ["0123456789AB", "0123456789a", "0123456789abc", "g123456789ab"],
    ids=["uppercase", "too-short", "too-long", "not-hex"],
)
def test_a_digest_is_twelve_lowercase_hex_characters(dossier_json, key, digest):
    dossier_json[key] = digest
    rejects_at(dossier_json, key)


# The record as a whole: every stored key, no other key, no assignment, and no append


@pytest.mark.parametrize("key", STORED_FIELDS)
def test_every_stored_key_is_required(dossier_json, key):
    del dossier_json[key]
    with pytest.raises(ValidationError) as caught:
        load(dossier_json)
    assert [(error["loc"], error["type"]) for error in caught.value.errors()] == [
        ((key,), "missing")
    ]


def test_unknown_keys_are_rejected(dossier_json):
    dossier_json["acres"] = 640.48
    rejects_at(dossier_json, "acres")


def test_the_model_is_frozen(dossier_json):
    """Pydantic raises ValidationError, not AttributeError, on assignment to a frozen
    model."""
    dossier = load(dossier_json)
    with pytest.raises(ValidationError, match="frozen"):
        dossier.aggregate = None


def test_parcels_and_answers_are_tuples(dossier_json):
    # A tuple has no append, so nothing joins a built dossier's parcels or answers in
    # place. Frozen alone stops assignment only.
    dossier = load(dossier_json)
    assert isinstance(dossier.parcels, tuple)
    assert isinstance(dossier.answers, tuple)


def test_lists_of_python_objects_are_rejected(dossier_json):
    fields = stored_fields(load(dossier_json))
    fields.update(parcels=list(fields["parcels"]), answers=list(fields["answers"]))
    with pytest.raises(ValidationError) as caught:
        Dossier(**fields)
    assert [(error["loc"], error["type"]) for error in caught.value.errors()] == [
        (("parcels",), "tuple_type"),
        (("answers",), "tuple_type"),
    ]
