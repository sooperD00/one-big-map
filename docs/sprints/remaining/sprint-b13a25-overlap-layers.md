# Flood, wetlands and land-status layers

**ID**: `[s-b13a25]`
**Status**: planned
**Phase**: Phase 0 — "One Parcel, Every Answer"

Adds the overlap kind with its ε band, and answers `flood`, `wetlands` and `land_status` from NFHL, NWI and SMA.

**Kind:** feature. The import graph orders the commits: the overlap kind, then the layer modules that set its parameters.
**Legs:** each adds one class of thing a red suite can blame: the overlap engine, then NFHL's mapping, then NWI's and SMA's.
- a — the overlap kind on synthetic features: the query window in the decision below, unions per category, the mapped and ε-bound overlaps with their documented keys, judged at both bounds by foundation's ε-band verdict, and the ε form of the rule text.
- b — `flood` on NFHL: confirm layer 28 from its metadata, then the Special Flood Hazard Area constraint, the undetermined and floodway fractions, `zones`, and `unknown` past `max_undetermined_fraction`, with fixtures recorded around the demo parcel.
- c — `wetlands` on NWI and `land_status` on SMA: confirm NWI's layer from its metadata, then the Cowardin `types`, the SMA category table with every listed category shrunk or grown together, `doi_fraction`, and both layers' standing caveats, with recorded fixtures.

**Entry gate:** required:
- [s-faab97-a], [s-faab97-c], [s-faab97-d] and [s-faab97-e] before leg a: the LayerAnswer models and number formats, the ε overlap bounds and query envelopes, the threshold and region files, and the layer protocol with its ε-band verdict and rule text.
- [s-8df673-a] before leg a: the ArcGIS REST client the kind fetches features through, and the fixture harness.
- [s-8df673-b] before leg b: the demo parcel's recorded geometry, which legs b and c record their fixtures around.

**Why now** The ε band is the design's central idea, and this sprint is where it first meets real data. Two of its three endpoints, NFHL and NWI, are still marked "Confirm when wiring" in the spec, so wiring them early finds out sooner whether they behave as the spec assumes. Any order works among the three layer sprints.

**Decision** (2026-10-01): a spec edit, made before the overlap kind is coded. The feature query sends the envelope of the parcel grown by ε + 1 m, computed in the measurement CRS and sent as CRS84. Features come back whole, and the ε geometry is computed locally. Convert the envelope with pyproj's `transform_bounds`, which densifies its edges, so the CRS84 box still contains the grown parcel.
