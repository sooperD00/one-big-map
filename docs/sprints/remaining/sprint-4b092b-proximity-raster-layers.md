# Streams, transmission and slope layers

**ID**: `[s-4b092b]`
**Status**: planned
**Phase**: Phase 0 — "One Parcel, Every Answer"

Adds the proximity and raster kinds, and answers `hydrology` from NHD, `transmission` from the pinned HIFLD snapshot, and `slope` from 3DEP.

**Decision** (2026-10-01):
- A spec edit, made before the proximity kind is coded: the feature query sends the envelope of the parcel grown by `search_radius_m` + ε, computed in the measurement CRS and sent as CRS84. Convert the envelope with pyproj's `transform_bounds`, which densifies its edges, so the CRS84 box still contains the grown parcel.
- `transmission` reads the snapshot with stdlib `sqlite3` and shapely, not pyogrio. A GeoPackage geometry blob isn't plain WKB: it starts with a header `shapely.from_wkb` can't read, 8 bytes plus an envelope of 0, 32, 48, 48 or 64 bytes as flags bits 1–3 say, so the header is stripped first. The lines load once at startup, filtered to the region's padded `bbox` (see [s-faab97]'s decision), into a shapely `STRtree` built in the measurement CRS. A nearest-line search in degrees picks the wrong line at 33.7° N.
