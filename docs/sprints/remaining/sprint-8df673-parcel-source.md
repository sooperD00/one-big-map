# Parcel data source

**ID**: `[s-8df673]`
**Status**: planned
**Phase**: Phase 0 — "One Parcel, Every Answer"

Reads Maricopa parcels through the parcel port, with the shared ArcGIS REST client and fixture harness, all six `maricopa` methods, and the `regrid` stub.

**Decision** (2026-10-01): a spec edit, made before the ArcGIS client is coded. A failed metadata read (`maxRecordCount`) doesn't stop startup. The read is retried when the source is first used, and while it keeps failing the source is unavailable: `SourceUnavailable` from an adapter, an `unavailable` answer from a layer.
