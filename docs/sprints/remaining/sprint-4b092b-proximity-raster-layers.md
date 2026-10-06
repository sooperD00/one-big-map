# Streams, transmission and slope layers

**ID**: `[s-4b092b]`
**Status**: planned
**Phase**: Phase 0 — "One Parcel, Every Answer"

Adds the proximity and raster kinds, and answers `hydrology` from NHD, `transmission` from the pinned HIFLD snapshot, and `slope` from 3DEP.

**Kind:** feature. The import graph orders the commits: the proximity kind, then the modules that set its parameters. The raster kind and `slope` stand apart.
**Legs:** each adds one class of thing a red suite can blame: the proximity engine with NHD's mapping, the snapshot reader, the raster engine with 3DEP's.
- a — the proximity kind and `hydrology` on NHD: the query window in the decision below, classes and the qualifying predicate, distance bounds judged by foundation's ε-band verdict, nothing within `search_radius_m` read as beyond it, and `length_m_by_class`, with fixtures recorded around the demo parcel.
- b — `transmission` from the pinned snapshot: the reader and index ADR-002 decides, loading only the lines inside the padded `bbox` it is handed, lines qualifying on `min_voltage_kv`, `source_date` from the latest `SOURCEDATE`, and the snapshot's SHA-256 in `version`. Its tests use a small GeoPackage fixture, never the 92 MB file.
- c — the raster kind and `slope` on 3DEP: confirm `exportImage` from the service's metadata, then the export in the measurement CRS at 10 m, Horn slope over the parcel buffered inward 10 m, and NoData and empty-zone handling, with the spec's synthetic-plane check and fixtures recorded around the demo parcel.

**Entry gate:** required:
- [s-faab97-a], [s-faab97-c], [s-faab97-d] and [s-faab97-e] before leg a: the LayerAnswer models and number formats, the distance bounds and query envelopes, the threshold and region files with the snapshot check, and the layer protocol with its ε-band verdict and rule text.
- [s-8df673-a] before leg a: the ArcGIS REST client that NHD's queries and 3DEP's export go through, and the fixture harness.
- [s-8df673-b] before leg a: the demo parcel's recorded geometry, which legs a and c record their fixtures around.

**Why now** With the other two layer sprints, it completes the nine live layers the dossier sprint assembles. Its risks are its own: 3DEP's `exportImage` is still marked "Confirm when wiring" in the spec, and the snapshot reader is new code under ADR-002. The snapshot itself is in hand. Any order works among the three layer sprints.

**Decision** (2026-10-01):
- A spec edit, made before the proximity kind is coded: the feature query sends the envelope of the parcel grown by `search_radius_m` + ε, computed in the measurement CRS and sent as CRS84. Convert the envelope with pyproj's `transform_bounds`, which densifies its edges, so the CRS84 box still contains the grown parcel.
- `transmission` reads and indexes the snapshot as [ADR-002](../../decisions/adr-002-geopackage-snapshot-reader.md) decides.

**Watch**
- (leg c) Cast the 3DEP grid with `astype(np.float64)` and hand out Python numbers with `float(...)` and `int(...)`. Test that `value`, `detail` and `rule` hold only Python numbers. `format_number` raises `TypeError` on `np.float32`, so a missed conversion fails the first slope test (D11).
- (legs a and b) `method` names the thresholds that select which features count: hydrology's `flag_classes`, transmission's voltage floor. Test that transmission's `method` contains `115 kV` (D8).
- (legs a and b) When nothing qualifies within `search_radius_m`, `value`, `statistic` and `units` are null and the verdict is still `pass` or `fail`, so the record requires a `rule` (D12). Use the renderer's bound form: `flagged_flowline_distance_m > search_radius_m 1000.0 >= 0` for hydrology, `qualifying_line_distance_m > search_radius_m 25000.0 >= flag_max_m 8000.0` for transmission.
