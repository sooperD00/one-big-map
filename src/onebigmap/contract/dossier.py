"""The Dossier: one screening result (interface spec, The Dossier object).

A dossier holds the parcels that were asked about, every layer's answer about each one,
and the threshold and region files that judged them. This file builds it in reading
order:

1. The ranking. `worst_of` and `count_verdicts` turn a run of verdicts into the two
   summaries. All eight verdicts are counted. Only `fail`, `flag` and `pass` are ranked.
2. `Aggregate`, the summary across several parcels. Nothing computes it yet, so Phase 0
   returns null.
3. `Dossier`: its stored fields, then the two derived ones. `worst_verdict` and
   `verdict_counts` are computed from `answers` on every read, so they can't drift.
4. The rules. Two field validators hold an input that states a summary to the computed
   one. Two model validators hold the parcels to one county, each once, and every
   answer to the dossier it sits in.

A stored field is a column. A derived field is a formula cell: it shows in the export
and nobody types it in. A rule across fields is a table CHECK.

Comments that start "Import time", "Load time", "Read time" or "Dump time" mark when
each part of the file runs.

(See docs/field-guide.md#dossiers-worst-verdict-counts-digests.)
"""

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

# Import time. Everything at module level runs once, when this file is first imported:
# the ranking, the helpers and the two classes are built then.
RANKED_VERDICTS = (Verdict.FAIL, Verdict.FLAG, Verdict.PASS)
"""Worst first. The other five verdicts are not ranked, on purpose. (See
docs/field-guide.md#dossiers-worst-verdict-counts-digests.)"""


# The next two have no leading underscore: they are public, and the package exports
# them in `__all__`. An underscore marks a name as private to its file. That is a
# convention, not a lock. Both take plain verdicts, so code outside the contract can
# reuse them. `_ranked`, further down, is the private one.
# [SPRINT-faab97-e-CLEANUP] Nothing outside this file calls them yet. Engine foundation,
# leg e (the layer protocol) is their first planned caller. When it calls them, say so
# here and drop this marker.
def worst_of(verdicts: Iterable[Verdict]) -> Verdict | None:
    """`fail` over `flag` over `pass`. None when none of the three is present.

    Reads `verdicts` once. A generator works, and is spent afterwards.
    """
    present = set(verdicts)
    return next((verdict for verdict in RANKED_VERDICTS if verdict in present), None)


def count_verdicts(verdicts: Iterable[Verdict]) -> dict[Verdict, int]:
    """A count for each of the eight verdicts, zeros included, in the spec's order.

    Reads `verdicts` once. A generator works, and is spent afterwards.
    """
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

    # Load time, first pass. Each field's type is checked, in the order written here.
    parcels: Annotated[tuple[Parcel, ...], Field(min_length=1)]
    answers: tuple[LayerAnswer, ...]
    threshold_set: NameAtVersion
    threshold_digest: FileDigest
    region_digest: FileDigest
    aggregate: Aggregate | None
    assembled_at: UtcDatetime
    # Input only. Dump time: `exclude=True` keeps these two out of every dump.
    worst_verdict_given: RankedVerdict | None = Field(
        default=None, alias="worst_verdict", exclude=True, repr=False
    )
    verdict_counts_given: dict[Verdict, NonNegativeInt] | None = Field(
        default=None, alias="verdict_counts", exclude=True, repr=False
    )

    # Read time. Both are computed on every access, and so on every dump.
    @computed_field
    @property
    def worst_verdict(self) -> RankedVerdict | None:
        return worst_of(answer.verdict for answer in self.answers)

    @computed_field
    @property
    def verdict_counts(self) -> dict[Verdict, int]:
        return count_verdicts(answer.verdict for answer in self.answers)

    # Load time, still the first pass. A field validator runs right after its own
    # field's type check, and only when its key is in the input.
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

    # Load time, second pass. A model validator runs once every field has passed, and
    # gets the finished Dossier as `self`.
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
