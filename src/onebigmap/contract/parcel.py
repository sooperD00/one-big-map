"""The Parcel object, MailAddress and parcel identity (interface spec)."""

from datetime import date
from typing import Annotated, NamedTuple, Self

from pydantic import BeforeValidator, field_validator, model_validator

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
    """`(county_fips, apn_normalized)`. Serializes as a two-element JSON array."""

    county_fips: CountyFips
    apn_normalized: ApnNormalized


def _collapse_whitespace(value: object) -> object:
    if not isinstance(value, str):
        return value
    return " ".join(value.split()) or None


AddressPart = Annotated[str | None, BeforeValidator(_collapse_whitespace)]


class MailAddress(ContractModel):
    """Each part has whitespace runs collapsed, its ends stripped, and "" made null.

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
    county_fips: CountyFips
    apn_normalized: ApnNormalized
    apn_raw: NonEmptyStr
    geometry: Geometry
    # A float's unit sits in its field metadata, for the projection loader to read.
    # A nullable float keeps the unit outside the union, or the metadata is lost.
    computed_acres: Annotated[float, Unit.ACRES]
    assessor_acres: Annotated[float | None, Unit.ACRES] = None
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

    @property
    def parcel_id(self) -> ParcelId:
        return ParcelId(self.county_fips, self.apn_normalized)

    @field_validator("mail_address")
    @classmethod
    def _all_null_address_is_null(cls, value: MailAddress | None) -> MailAddress | None:
        if value is not None and not any(value.model_dump().values()):
            return None
        return value

    @model_validator(mode="after")
    def _blank_or_redacted_owner_has_no_normalized_name(self) -> Self:
        if self.owner_name_normalized is not None:
            if self.owner_redacted:
                raise ValueError("a redacted owner has no owner_name_normalized")
            if self.owner_name_raw is None:
                raise ValueError("a blank owner has no owner_name_normalized")
        return self
