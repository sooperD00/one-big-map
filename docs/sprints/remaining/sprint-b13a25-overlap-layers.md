# Flood, wetlands and land-status layers

**ID**: `[s-b13a25]`
**Status**: planned
**Phase**: Phase 0 — "One Parcel, Every Answer"

Adds the overlap kind with its ε band, and answers `flood`, `wetlands` and `land_status` from NFHL, NWI and SMA.

**Decision** (2026-10-01): a spec edit, made before the overlap kind is coded. The feature query sends the envelope of the parcel grown by ε + 1 m, computed in the measurement CRS and sent as CRS84. Features come back whole, and the ε geometry is computed locally. Convert the envelope with pyproj's `transform_bounds`, which densifies its edges, so the CRS84 box still contains the grown parcel.
