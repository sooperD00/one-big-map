"""The Parcel object, MailAddress and parcel identity (interface spec).

Beacuse Python never enforces type hints. Pydantic reads them and enforces 
them, but only inside models.

(See docs/field-guide.md#parcels-assessor-data.)
"""

from datetime import date
from typing import Annotated, NamedTuple, Self

from pydantic import BeforeValidator, Field, field_validator, model_validator

from onebigmap.contract.enums import Unit
from onebigmap.contract.fields import (
    ApnNormalized,
    ContractModel,
    CountyFips,
    NameAtVersion,
    NonEmptyStr,
    UtcDatetime,
)
from onebigmap.contract.geojson import Geometry


class ParcelId(NamedTuple):
    """`(county_fips, apn_normalized)`. Serializes as a two-element JSON array.
        APNs repeat across counties, so the ID is the pair (county_fips, apn_normalized)
    """

    county_fips: CountyFips
    apn_normalized: ApnNormalized


def _collapse_whitespace(value: object) -> object:
    if not isinstance(value, str):
        return value
    return " ".join(value.split()) or None


AddressPart = Annotated[str | None, BeforeValidator(_collapse_whitespace)]


class MailAddress(ContractModel):
    """Each part has whitespace runs collapsed, its ends stripped, and "" made null.
    An address is never a join key, so it needs no raw copy.
    Nothing else changes: no case changes and no abbreviation expansion.
    """

    line1: AddressPart = None
    line2: AddressPart = None
    city: AddressPart = None
    state: AddressPart = None
    postal_code: AddressPart = None
    country: AddressPart = None
    care_of: AddressPart = None


class Parcel(ContractModel):
    """APN and owner will be join keys, so they keep raw/normalized pairs:
    raw for display, normalized for joins"""
    county_fips: CountyFips
    apn_normalized: ApnNormalized
    apn_raw: NonEmptyStr
    geometry: Geometry
    # A float's unit sits in its field metadata, for the projection loader to read.
    # A nullable float keeps the unit outside the union, or the metadata is lost.
    # Both acreages are divisors (overlap_fraction, acreage_gap_fraction), so 0 is refused.
    computed_acres: Annotated[float, Field(gt=0), Unit.ACRES]
    assessor_acres: Annotated[float | None, Field(gt=0), Unit.ACRES] = None
    owner_name_raw: NonEmptyStr | None = None
    owner_name_normalized: NonEmptyStr | None = None
    owner_norm_version: NameAtVersion
    owner_redacted: bool
    mail_address: MailAddress | None = None
    jurisdiction: NonEmptyStr | None = None
    zoning: NonEmptyStr | None = None
    plss: NonEmptyStr | None = None
    last_sale_date: date | None = None
    last_sale_price: int | None = None
    last_sale_deed_id: NonEmptyStr | None = None
    source_name: NameAtVersion
    source_fetched_at: UtcDatetime

    # Not a field: built from the two stored fields on each read, so it never drifts.
    # Computed each time you read it. Not stored and not in the JSON. A "formula" column.
    @property
    def parcel_id(self) -> ParcelId:
        return ParcelId(self.county_fips, self.apn_normalized)

    # A rule on one field, run while the Parcel is still being built. (no `self` yet)
    # An object can't turn itself into null, only its parent can
    @field_validator("mail_address")
    @classmethod
    def _all_null_address_is_null(cls, value: MailAddress | None) -> MailAddress | None:
        if value is not None and not any(value.model_dump().values()):
            return None
        return value
    
    # A rule across fields, run after every field passes.
    # It gets the finished Parcel as self and returns it
    @model_validator(mode="after")
    def _blank_or_redacted_owner_has_no_normalized_name(self) -> Self:
        if self.owner_name_normalized is not None:
            if self.owner_redacted:
                raise ValueError("a redacted owner has no owner_name_normalized")
            if self.owner_name_raw is None:
                raise ValueError("a blank owner has no owner_name_normalized")
        return self
