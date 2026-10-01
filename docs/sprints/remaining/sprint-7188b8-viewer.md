# Demo viewer

**ID**: `[s-7188b8]`
**Status**: planned
**Phase**: Phase 0 — "One Parcel, Every Answer"

Adds a disposable React + MapLibre viewer for everything on the implementation plan's Viewer list, built only on what the service returns.

**Kind:** feature. The import graph orders the commits: the API client and the map, then the panels that read from them.
**Legs:** each adds one class of thing a red suite can blame: the map and the dossier list, then a row's detail, then the comps, owner and export views.
- a — the Vite, React and MapLibre scaffold with a keyless basemap whose terms allow a recorded demo, parcel outlines from `/parcels`, and a click that opens the dossier's rows with verdict, value and units under the verdict counts and worst verdict, plus README instructions for running it.
- b — a row's detail: `source`, `source_date` and `fetched_at`, whether it came from the cache or is `stale`, the method, positional error and basis, ε, the rule and the caveats, with an ε-band verdict showing its two bounds.
- c — comps as deed-grouped sales beside the parcel's own last sale price ÷ assessor acres, the owner's block highlighted on the map with candidates listed apart from `/portfolio`, and an export button.

**Entry gate:** required:
- [s-8fc4a3-a] before leg a: `/parcels`, `/dossier` and `/portfolio`, with the OpenAPI document that describes them.
- [s-8fc4a3-b] before leg c: `/export`, for the export button.

**Why now** The demo is seen through the viewer: the recording and any live walkthrough happen in it. It's deliberately disposable and built only on the routes, so it follows them. The demo pack waits on it.
