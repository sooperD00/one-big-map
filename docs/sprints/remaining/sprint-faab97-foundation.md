# Engine foundation

**ID**: `[s-faab97]`
**Status**: planned
**Phase**: Phase 0 — "One Parcel, Every Answer"

Adds the package and everything the adapters and layers import: the contract models, APN and owner normalization, measurement geometry with the ε band, the config loaders, and the layer protocol with the `species` and `permits` stubs.

**Decision** (2026-10-01): spec edits, each made before the code it shapes.
- Before the contract models: `LayerAnswer` gains `stale: bool`, set by the assembler the way it sets `from_cache`, and true only when `from_cache` is. The stale caveat stays, but nothing reads its wording.
- Before the config loaders: region files gain `bbox: [min_lon, min_lat, max_lon, max_lat]`, in CRS84. For `maricopa-az` it's `[-113.34, 32.69, -111.08, 34.05]   # CRS84; extent of the Assessor's parcel layer, rounded outward`, converted from the extent the live parcel layer reports. The loader pads it by the largest `search_radius_m` (25 km, `transmission`'s) before anything is filtered by it.
