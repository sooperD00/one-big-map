# Streams, transmission and slope layers

**ID**: `[s-4b092b]`
**Status**: planned
**Phase**: Phase 0 — "One Parcel, Every Answer"

Adds the proximity and raster kinds, and answers `hydrology` from NHD, `transmission` from the pinned HIFLD snapshot, and `slope` from 3DEP.

**Decision** (2026-10-01):
- A spec edit, made before the proximity kind is coded: the feature query sends the envelope of the parcel grown by `search_radius_m` + ε, computed in the measurement CRS and sent as CRS84. Convert the envelope with pyproj's `transform_bounds`, which densifies its edges, so the CRS84 box still contains the grown parcel.
- `transmission` reads and indexes the snapshot as [ADR-002](../../decisions/adr-002-geopackage-snapshot-reader.md) decides.
