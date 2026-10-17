"""The parcel source port (interface spec, Parcel source port).

The engine asks for parcels only through this file. Each upstream gets an adapter that
answers the same six lookups, so nothing else knows what an upstream looks like. The
file declares, in reading order:

1. `BBox`, the box every area lookup takes: four numbers, longitude first.
2. `Page`, a capped result. It carries `truncated` because a cut-off list looks
   complete, and a count or sum over it is silently low.
3. `SourceUnavailable`, the one error an adapter lets out. A layer turns it into an
   `unavailable` answer.
4. `ParcelSource`: the six lookups, and three attributes that identify the adapter.
   `name` and `version` are stamped on every Parcel as `name@version`. `coverage`
   matches a region file to its adapter.

The port is a fab's equipment interface standard: the host sends every tool the same
messages, and each tool's driver translates. An adapter is the driver.

| Situation | Behavior |
| --- | --- |
| Nothing found | `get_by_id` returns `None`. The other methods return an empty result |
| County or point outside `coverage` | Same as nothing found |
| Upstream error, timeout, or 429/5xx after retries | Raise `SourceUnavailable` |
| More results than `limit` | Return `limit` parcels with `truncated=True` |

`limit` is at least 1. Callers guarantee it, and adapters may assume it.

(See docs/field-guide.md#parcel-sources-ports-caps-coverage.)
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
    """One capped result plus a flag. It is not pagination.

    There is no page number, no cursor and no next page to ask for. The adapter pages
    through the upstream itself (an ArcGIS layer caps each request, often at 1,000
    rows) and hands back at most `limit` parcels. `truncated` is True when more matched
    than came back. Exactly `limit` matches is not truncated.
    """

    parcels: tuple[Parcel, ...]
    truncated: bool
    """True when more matched than were returned."""


class SourceUnavailable(Exception):
    """The upstream errored, timed out, or answered 429/5xx after retries.

    Raise it as `SourceUnavailable("<name>: <what failed>") from error`. The message
    reaches the dossier as a caveat, so it never holds request parameters: an owner
    query is a name.
    """


class ParcelSource(Protocol):
    """The six lookups every parcel adapter answers.

    Match it by shape and never subclass it. A subclass that forgets a method inherits
    the empty body here, and awaiting it returns `None`.
    """

    name: str
    """Registry key, e.g. "maricopa"."""
    version: str
    """Changes when the field mapping changes."""
    coverage: frozenset[str]
    """County FIPS codes this adapter answers for."""

    async def get_by_id(self, county_fips: str, apn_normalized: str) -> Parcel | None:
        """The parcel, or `None`. `None` also covers a county outside `coverage`."""
        ...

    async def get_by_point(self, lon: float, lat: float) -> list[Parcel]:
        """Every parcel the point intersects. Often several.

        A point on a lot line returns both neighbors, and stacked condominiums share a
        footprint.
        """
        ...

    async def get_by_bbox(self, bbox: BBox, limit: int) -> Page:
        """Parcels that intersect the box, a shared edge included.

        Which ones a truncated page keeps is the adapter's choice.
        """
        ...

    async def get_by_owner(self, county_fips: str, owner_query: str, limit: int) -> Page:
        """Parcels whose raw owner name could match.

        It over-returns on purpose; the caller classifies.
        """
        ...

    async def get_by_deed(self, county_fips: str, deed_id: str, limit: int) -> Page:
        """Parcels whose last sale is this deed.

        A parcel resold since is missing. Empty when the source has no deed ids.
        """
        ...

    async def get_recent_sales(
        self,
        county_fips: str,
        bbox: BBox,
        since: date,
        min_assessor_acres: float,
        limit: int,
    ) -> Page:
        """Parcels in the box sold on or after `since`, newest first.

        It over-returns, and the caller re-filters. A truncated page has lost the
        oldest sales.
        """
        ...
