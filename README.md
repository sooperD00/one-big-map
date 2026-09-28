# One Big Map

Click a parcel. Get the answer a land analyst would otherwise assemble from four browser tabs.

A parcel-screening service for utility-scale renewable energy siting. Give it an assessor parcel number and it returns ownership, the owner's full portfolio, comparable sales, buildability, hydrology, species risk, federal land status and transmission proximity. Every answer arrives with the source, the source date, the resolution and the positional error that produced it.

Prototype. Built against Maricopa County, Arizona.

## Goal

Automate the mechanical parts of a workflow that already exists, and leave the judgment where it already lives.

Land analysts screen sites by hand today. The work is real and the people doing it stay. What they should not be doing is copying an APN between a county GIS viewer, an assessor search, an elevation map and a spreadsheet. This service does the copying and the arithmetic. The analyst keeps the decision and sees every number the decision rests on.

Three commitments hold that shape:

1. **Every layer returns a self-describing record, never a bare value.** Slope from a 10 m raster and flood status from a polygon with 50 m positional error are different kinds of fact. Returning both as booleans destroys what an analyst needs in order to judge whether to trust them.
2. **Judgment lives in versioned config.** What counts as too steep belongs to a land analyst, not to a function. Thresholds sit in YAML, each rule tagged with how confident it is, and every verdict records which version produced it.
3. **The parcel source is a plug.** The engine takes parcel geometry as input and never owns the source. Adopting this service does not mean re-buying data an organization already licenses.

The design problem underneath all three: these layers were compiled from different surveys, at different dates, at different resolutions, and they disagree about where things are. Overlaying them without tracking the disagreement produces answers that look precise and are not.

## Non-goals

Workflow state, interconnection queue position, layout and yield modelling, multi-county support, authentication. The permit layer is defined in the contract and returns `unknown`, because no queryable source exists for it.

## Stack

| Concern | Choice | Why |
| --- | --- | --- |
| Language | Python 3.12 | |
| Contract | Pydantic v2 | The `LayerAnswer` record *is* the model; validation and contract are the same object |
| HTTP | httpx, async | Ten layers fan out concurrently |
| Geometry | Shapely, pyproj | Overlap fractions, buffers, CRS transforms |
| Raster statistics | ArcGIS ImageServer server-side stats; rasterio as fallback | Avoids pulling DEM tiles for a zonal mean |
| API | FastAPI | |
| Cache | SQLite | File-based, no infrastructure to stand up for a demo |
| Config | PyYAML | Thresholds and column projections are meant to be edited by people who do not write Python |
| Viewer | React, TypeScript, Vite, MapLibre GL | Deliberately disposable |
| Tests | pytest, respx (an httpx mock layer) | Recorded fixtures per upstream source |

**On the viewer.** It is a demo surface, not the deliverable. The deliverable is the service behind it, which returns GeoJSON and JSON and can be wired into an existing ArcGIS Enterprise portal without adopting any of this front end.

## Repo structure

```
one-big-map/
├── config/
│   ├── thresholds/
│   │   └── solar-utility-scale.yaml    # verdict rules, versioned, SME-editable
│   └── projections/
│       └── land-screening-v1.yaml      # spreadsheet export columns
├── docs/
│   ├── architecture.svg
│   ├── design.md                       # why it's shaped this way
│   └── interface-spec.md               # the object shapes; read this first
├── src/onebigmap/
│   ├── contract/                       # Parcel, LayerAnswer, Dossier
│   ├── parcels/
│   │   ├── base.py                     # the adapter port
│   │   └── maricopa.py
│   ├── layers/                         # one module per layer, same interface
│   │   ├── base.py
│   │   ├── ownership.py
│   │   ├── slope.py
│   │   ├── flood.py
│   │   └── ...
│   ├── geometry/                       # CRS registry, overlap and buffer math
│   ├── thresholds/                     # YAML loading, verdict evaluation
│   ├── cache/                          # SQLite
│   └── api/                            # FastAPI routes
├── viewer/                             # React + MapLibre. Disposable
└── tests/
    └── fixtures/                       # recorded upstream responses
```

## System

![One Big Map system view](docs/architecture.svg)

## Data sources

All public, all free at prototype scale: Maricopa County Assessor (ArcGIS REST), USGS 3DEP, FEMA NFHL, USGS NHD, USFWS NWI, USFWS IPaC, BLM Surface Management Agency, HIFLD.

Two caveats that belong in front of anyone evaluating this. Maricopa's open data terms prohibit download for commercial intent or resale absent a sublicensing agreement, so production needs either a conversation with their GIS office or a licensed feed. HIFLD transmission data moved to restricted access at DHS and public mirrors are roughly 2022 vintage.

## Status

Prototype, single county, one threshold set. Most threshold values are tagged `confidence: guess` and are meant to be argued with.

## License

Apache License 2.0.
