"""The Dossier object and its verdict summaries (interface spec, The Dossier object)."""

from collections.abc import Iterable
from typing import Annotated, Self

from pydantic import (
    AfterValidator,
    Field,
    NonNegativeInt,
    ValidationInfo,
    WithJsonSchema,
    computed_field,
    field_validator,
    model_validator,
)

from onebigmap.contract.answer import LayerAnswer
from onebigmap.contract.enums import Verdict
from onebigmap.contract.fields import (
    ContractModel,
    FileDigest,
    LayerKey,
    NameAtVersion,
    UtcDatetime,
)
from onebigmap.contract.parcel import Parcel

RANKED_VERDICTS = (Verdict.FAIL, Verdict.FLAG, Verdict.PASS)
"""Worst first. The other five verdicts are not ranked."""


def worst_of(verdicts: Iterable[Verdict]) -> Verdict | None:
    """`fail` over `flag` over `pass`. None when none of the three is present."""
    present = set(verdicts)
    return next((verdict for verdict in RANKED_VERDICTS if verdict in present), None)


def count_verdicts(verdicts: Iterable[Verdict]) -> dict[Verdict, int]:
    """A count for each of the eight verdicts, zeros included, in the spec's order."""
    counts = dict.fromkeys(Verdict, 0)
    for verdict in verdicts:
        counts[verdict] += 1
    return counts


def _ranked(verdict: Verdict) -> Verdict:
    if verdict not in RANKED_VERDICTS:
        raise ValueError("only pass, flag or fail")
    return verdict


RankedVerdict = Annotated[
    Verdict,
    AfterValidator(_ranked),
    # A JSON Schema can't show the validator, so the type names the three itself.
    WithJsonSchema(
        {"enum": [verdict.value for verdict in RANKED_VERDICTS], "type": "string"}
    ),
]


class Aggregate(ContractModel):
    """The N>1 summary. Phase 0 returns null; nothing computes this yet."""

    total_assessor_acres: float | None
    total_computed_acres: float
    distinct_owners: NonNegativeInt
    worst_verdict_by_layer: dict[LayerKey, RankedVerdict | None]


class Dossier(ContractModel):
    """`verdict_counts` and `worst_verdict` are derived from `answers`.

    On input they may be omitted; if present, they must equal the derived values, so a
    dossier dumped to JSON loads back equal. The two `*_given` fields receive those two
    input keys. Each has a field validator that compares the input with the value
    derived from `answers`, then stores None, so nothing the input said is kept or
    serialized. `answers` is declared above them on purpose: a field validator sees
    only the fields declared before it, and the disagreement tests in test_dossier.py
    fail if the order changes. (A model-level wrap or before validator can't do this
    job: on a strict model it makes JSON input validate as Python input, which rejects
    date strings and coordinate arrays.)
    """

    parcels: Annotated[tuple[Parcel, ...], Field(min_length=1)]
    answers: tuple[LayerAnswer, ...]
    threshold_set: NameAtVersion
    threshold_digest: FileDigest
    region_digest: FileDigest
    aggregate: Aggregate | None
    assembled_at: UtcDatetime
    worst_verdict_given: RankedVerdict | None = Field(
        default=None, alias="worst_verdict", exclude=True, repr=False
    )
    verdict_counts_given: dict[Verdict, NonNegativeInt] | None = Field(
        default=None, alias="verdict_counts", exclude=True, repr=False
    )

    @computed_field
    @property
    def worst_verdict(self) -> RankedVerdict | None:
        return worst_of(answer.verdict for answer in self.answers)

    @computed_field
    @property
    def verdict_counts(self) -> dict[Verdict, int]:
        return count_verdicts(answer.verdict for answer in self.answers)

    @field_validator("worst_verdict_given")
    @classmethod
    def _worst_verdict_agrees(cls, given: Verdict | None, info: ValidationInfo) -> None:
        answers = info.data.get("answers")
        if answers is not None and given != worst_of(
            answer.verdict for answer in answers
        ):
            raise ValueError("worst_verdict must equal the value derived from answers")
        return None

    @field_validator("verdict_counts_given")
    @classmethod
    def _verdict_counts_agree(
        cls, given: dict[Verdict, int] | None, info: ValidationInfo
    ) -> None:
        answers = info.data.get("answers")
        if answers is not None and given != count_verdicts(
            answer.verdict for answer in answers
        ):
            raise ValueError("verdict_counts must equal the value derived from answers")
        return None

    @model_validator(mode="after")
    def _parcels_are_distinct_and_in_one_county(self) -> Self:
        if len({parcel.parcel_id for parcel in self.parcels}) != len(self.parcels):
            raise ValueError("every parcel appears once in parcels")
        counties = sorted({parcel.county_fips for parcel in self.parcels})
        if len(counties) > 1:
            found = " and ".join(counties)
            raise ValueError(f"every parcel in a dossier is in one county, not {found}")
        return self

    @model_validator(mode="after")
    def _answers_fit_the_dossier(self) -> Self:
        parcel_ids = {parcel.parcel_id for parcel in self.parcels}
        seen = set()
        for answer in self.answers:
            county, apn = answer.parcel_id
            if answer.parcel_id not in parcel_ids:
                raise ValueError(
                    f"answer {answer.layer} names a parcel not in parcels: "
                    f"county {county}, APN {apn}"
                )
            key = (answer.layer, answer.parcel_id)
            if key in seen:
                raise ValueError(
                    f"two answers for layer {answer.layer} on one parcel: "
                    f"county {county}, APN {apn}"
                )
            seen.add(key)
            if answer.threshold_set not in (None, self.threshold_set):
                raise ValueError(
                    f"answer {answer.layer} read a different threshold_set than the dossier"
                )
        if len(self.parcels) == 1 and self.aggregate is not None:
            raise ValueError("aggregate is null for a single parcel")
        return self
