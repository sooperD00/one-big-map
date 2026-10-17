"""The parcel source port (interface spec, Parcel source port).

| Situation | Behavior |
| --- | --- |
| Nothing found | `get_by_id` returns `None`. The other methods return an empty result |
| County or point outside `coverage` | Same as nothing found |
| Upstream error, timeout, or 429/5xx after retries | Raise `SourceUnavailable` |
| More results than `limit` | Return `limit` parcels with `truncated=True` |

`limit` is at least 1. Callers guarantee it, and adapters may assume it.

Adapters are plain classes that match `ParcelSource` by shape. Never subclass it: an
unwritten method would run the protocol's empty body and return `None`.
"""

from dataclasses import dataclass
from datetime import date
from typing import Protocol

from onebigmap.contract import Parcel

__all__ = ["BBox", "Page", "ParcelSource", "SourceUnavailable"]

BBox = tuple[float, float, float, float]
"""(min_lon, min_lat, max_lon, max_lat), CRS84."""


@dataclass(frozen=True)
class Page:
    parcels: tuple[Parcel, ...]
    truncated: bool
    """True when more matched than were returned."""


class SourceUnavailable(Exception):
    """The upstream errored, timed out, or answered 429/5xx after retries."""


class ParcelSource(Protocol):
    name: str
    """Registry key, e.g. "maricopa"."""
    version: str
    """Changes when the field mapping changes."""
    coverage: frozenset[str]
    """County FIPS codes this adapter answers for."""

    async def get_by_id(self, county_fips: str, apn_normalized: str) -> Parcel | None: ...

    async def get_by_point(self, lon: float, lat: float) -> list[Parcel]: ...

    async def get_by_bbox(self, bbox: BBox, limit: int) -> Page: ...

    async def get_by_owner(self, county_fips: str, owner_query: str, limit: int) -> Page: ...

    async def get_by_deed(self, county_fips: str, deed_id: str, limit: int) -> Page: ...

    async def get_recent_sales(
        self,
        county_fips: str,
        bbox: BBox,
        since: date,
        min_assessor_acres: float,
        limit: int,
    ) -> Page: ...
