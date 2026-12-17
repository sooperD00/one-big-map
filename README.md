# One Big Map

> Status: early prototype. The data contract is built and tested; the data connectors, API and map viewer are designed, not built.

A parcel-screening service for utility-scale renewable energy siting. Prototype. Built against Maricopa County, Arizona.

Click a parcel. Get the answer a land analyst would otherwise assemble from four browser tabs.

A parcel-screening service for utility-scale renewable energy siting. Give it an assessor parcel number and it returns ownership, the owner's portfolio, comparable sales, buildability, flood, wetlands, stream crossings, land status and transmission proximity. Every answer arrives with the source, the source date, the resolution and the positional error that produced it, wherever the source provides them.

## The problem

A developer has to show control of the land before a utility-scale project can ask for a place on the grid. Under FERC Order No. 2023, the model procedures for connecting a large generator (more than 20 MW) require evidence of site control over at least 90% of the site when the request is filed, and over all of it when the facilities study agreement is signed. Site control means owning the land, leasing it, or holding an option to do either. ([88 FR 61014](https://www.federalregister.gov/documents/2023/09/06/2023-16628/improvements-to-generator-interconnection-procedures-and-agreements); [pro forma LGIP](https://www.ferc.gov/sites/default/files/2024-08/LGIP.pdf), sections 3.4.2 and 8.1.)

So the land gets picked first, and picking it is slow. A land analyst screens a site by copying one parcel number between a county map, an assessor search, an elevation map and a spreadsheet, one parcel after another. Until that is done, nobody knows which owners to approach. A constraint found late, such as a floodway nobody measured, turns up after a lease is already being negotiated.

## What it does

One Big Map does the copying and the arithmetic. Give it a parcel number, and each of eleven layers answers one question about that parcel: who owns it, what else they own, what nearby land sold for, how steep it is, whether it floods, whether it holds wetlands or streams, who manages the land, and how far it sits from a transmission line. Every answer arrives with the source, the source date, the resolution and the positional error that produced it, wherever the source provides them.

What comes back is a dossier: the report an analyst gets for the parcels they asked about. It holds every layer's answer, the thresholds that judged them, and a count of the verdicts. A parcel is the subject, each layer's answer is one finding, and the dossier is the report. An analyst opens it by clicking a parcel in the viewer. A GIS team calls the same service from the portal it already runs.

## What that buys

- **An earlier start on site control.** A parcel's screen is one request, not a round of browser tabs. The developer knows sooner which parcels are worth an option, and which owners to approach first.
- **Less risk carried into a lease.** Each answer says what it rests on. A verdict that could go either way inside its error band is flagged, not rounded to a pass or a fail.
- **One report that everyone reads the same way.** Every dossier has the same shape, whoever ran it and whichever parcel it covers. Everyone who touches it learns to read it once.
- **The analyst keeps the judgment.** The thresholds sit in a config file an analyst can read and change. The service does the lookups, and the person makes the call.

## Goal

Automate the mechanical parts of a workflow that already exists, and leave the judgment where it already lives.

The work is real and the people doing it stay. The analyst keeps the decision and sees every number the decision rests on.

Three commitments hold that shape:

1. **Every layer returns a self-describing record, never a bare value.** Slope from a 10 m raster and flood status from a polygon with 30 m positional error are different kinds of fact. Returning both as booleans destroys what an analyst needs in order to judge whether to trust them.
2. **The parcel source is a plug.** The engine takes parcel geometry as input and never owns the source. Adopting this service does not mean re-buying data an organization already licenses.
3. **Judgment lives in versioned config.** What counts as too steep belongs to a land analyst, not to a function. Thresholds sit in YAML, each rule tagged with how confident it is, and every verdict records which version produced it.

The design problem underneath all three: these layers were compiled from different surveys, at different dates, at different resolutions, and they disagree about where things are. Overlaying them without tracking the disagreement produces answers that look precise and are not. [The essay](docs/ESSAY.md) works through that argument with numbers from the demo parcel.

## Where it fits

ArcGIS is the platform underneath, not the alternative. The Maricopa adapter reads the Assessor's ArcGIS REST service, most of the federal layers arrive the same way, and the service's GeoJSON loads into an ArcGIS Enterprise portal. ArcGIS doesn't hold the screening procedure: which layers to pull for a parcel, how to measure each one, which thresholds apply, and how much positional error each number carries. An analyst works through that procedure by hand today. This service encodes it, with the rules in versioned config where the analyst can read and change them.

Commercial siting platforms sell this kind of screening as a subscription, with national coverage and a hosted interface. This service is for a team that wants the screening logic in its own repository: thresholds its analysts set, verdicts that show the arithmetic behind them, and parcel data from whichever source the team already trusts.

## Non-goals

Workflow state, interconnection queue position, layout and yield modelling, multi-county data, authentication. The region file and the parcel port leave room for a second county. The species and permit layers are defined in the contract and return `not_evaluated`: permits have no queryable source, and species is not wired yet.

## Stack

| Concern | Choice | Why |
| --- | --- | --- |
| Language | Python 3.14 | Newest release with wheels for every geo dependency |
| Contract | Pydantic v2 | The `LayerAnswer` record *is* the model; validation and contract are the same object |
| HTTP | httpx, async | The layers fan out concurrently |
| Geometry | Shapely, pyproj | Overlap fractions, buffers, CRS transforms |
| Raster statistics | ImageServer `exportImage`, rasterio, NumPy | A 10 m elevation grid per parcel is small; slope is computed locally in the measurement CRS |
| API | FastAPI | |
| Cache | SQLite | File-based, no infrastructure to stand up for a demo |
| Config | PyYAML | Regions, thresholds and column projections are meant to be edited by people who do not write Python |
| Viewer | React, TypeScript, Vite, MapLibre GL | Deliberately disposable |
| Tests | pytest, respx (an httpx mock layer) | Recorded fixtures per upstream source |

**On the viewer.** It is a demo surface, not the deliverable. The deliverable is the service behind it, which returns GeoJSON and JSON and can be wired into an existing ArcGIS Enterprise portal without adopting any of this front end.

## Repo structure

Ports and adapters, packaged by feature. A `port.py` is a port: its adapters each wrap a different outside system and can stand in for one another. A `base.py` is an extension point: every implementation runs and adds its own answer.

```
one-big-map/
├── config/
│   ├── app.yaml                        # timeouts, cache path, snapshot paths and checksums
│   ├── regions/
│   │   └── maricopa-az.yaml            # county, parcel adapter, measurement CRS, APN pattern, data terms
│   ├── thresholds/
│   │   └── solar-utility-scale.yaml    # verdict rules, versioned, SME-editable
│   └── projections/
│       └── land-screening-v1.yaml      # spreadsheet export columns
├── data/
│   └── snapshots/                      # pinned source files, e.g. the HIFLD transmission lines
├── docs/
│   ├── ESSAY.md                        # the argument the design follows from
│   ├── architecture.svg
│   ├── design.md                       # why it's shaped this way
│   ├── implementation-plan.md          # Phase 0 scope, and options that could follow
│   ├── interface-spec.md               # the object shapes; read this first
│   ├── decisions/                      # ADRs; ADR-001 is how sprints are planned and closed
│   ├── sprints/                        # plan.md (the order), one file per sprint, housekeeping, tech debt
│   └── reading/                        # one reading list per leg, handed to its coding session
├── src/onebigmap/
│   ├── contract/                       # Parcel, LayerAnswer, Dossier
│   ├── parcels/
│   │   ├── port.py                     # the parcel source port
│   │   ├── maricopa.py
│   │   └── regrid.py                   # stub: licensed national feed
│   ├── layers/                         # one module per layer, same interface
│   │   ├── base.py
│   │   ├── kinds/                      # overlap, proximity, raster, stub: one implementation each
│   │   ├── ownership.py
│   │   ├── slope.py
│   │   ├── flood.py
│   │   └── ...
│   ├── geometry/                       # CRS registry, overlap and buffer math
│   ├── thresholds/                     # YAML loading, verdict evaluation
│   ├── cache/                          # SQLite
│   └── api/                            # FastAPI routes
├── viewer/                             # React + MapLibre. Disposable
├── test-vehicles/                      # spikes and experiments, kept apart from src/
└── tests/
    └── fixtures/                       # recorded upstream responses
```

## System

![One Big Map system view](docs/architecture.svg)

## Data sources

All public, all free at prototype scale: Maricopa County Assessor (ArcGIS REST), USGS 3DEP, FEMA NFHL, USGS NHD, USFWS NWI, BLM Surface Management Agency, and an archived HIFLD transmission snapshot. USFWS IPaC is the planned species source.

Three caveats that belong in front of anyone evaluating this.

- The Maricopa Assessor publishes its data free, and Arizona treats public records used for anticipated monetary gain as commercial-purpose records. Production needs a confirmed commercial-purpose request or a licensed feed. Until then, the export withholds owner contact columns.
- HIFLD Open shut down in August 2025. The transmission layer reads a pinned snapshot of its last release.
- USGS retired the NHD in October 2023. It is available but no longer maintained.

## Status

Prototype, single county, one threshold set. Every threshold value is tagged `confidence: guess` and is meant to be argued with.

## License

Apache License 2.0.
