# Implementation Plan

## Vision

One parcel's site screen in seconds, with the source behind every number.

Thresholds an analyst can edit, a parcel source a team can swap, and verdicts that say how sure they are.

## Where things live

| Document | Holds |
| --- | --- |
| [README](../README.md) | What it is, the stack, the repo layout |
| [design.md](design.md) | Why it is shaped this way |
| [interface-spec.md](interface-spec.md) | The exact contract: objects, config files, routes |
| This file | What Phase 0 builds, and what could follow it |

## Objects

Full definitions in [interface-spec.md](interface-spec.md).

- **Parcel**: one assessor parcel, in the same shape whatever the source.
- **LayerAnswer**: one layer's answer about one parcel: value, verdict, source, source date, error figure, caveats.
- **Dossier**: every answer for a set of parcels, with verdict counts.
- **Region file**: everything that changes from county to county.
- **Threshold file**: the verdict numbers, each tagged with how confident it is.
- **Projection file**: the columns of the spreadsheet export.

---

## Phase 0 — "One Parcel, Every Answer"

**Goal**: A working demo on one real parcel, with every answer carrying its source. Shared as a three-minute recording, with an offer of a five-minute live walkthrough.

**Build scope**: Phase 0 only. Nothing under [After Phase 0](#after-phase-0-options) gets built until someone asks for it.

### Service

- Contract models from the spec: Parcel, LayerAnswer, Dossier.
- The parcel port, the `maricopa` adapter, and the `regrid` stub.
- The four shared layer kinds (overlap, proximity, raster, stub) and the three parcel layers. Nine layers answer live; `species` and `permits` are stubs.
- Region, threshold, projection and app config files, with the loader checks the spec lists for each.
- The SQLite cache, stale-on-error, and the `prewarm` command.
- Routes: `/dossier`, `/portfolio`, `/export`, `/parcels`.
- The HIFLD transmission snapshot, supplied rather than downloaded by the build. If the file named in `snapshots.transmission` is missing, stop and ask.
- Recorded fixtures for every upstream source. The spec's fixture checks run as tests.

### Viewer

Disposable. The deliverable is the service; the viewer only shows it.

- Parcel outlines on a map, from `/parcels`.
- Verdict counts at the top, with the worst verdict beside them.
- Click a parcel to open its dossier: one row per layer, with verdict, value and units.
- Open a row to see its source, `source_date` and `fetched_at`, whether it came from the cache or is stale, the method, the positional error and its basis, ε, the rule and the caveats.
- A verdict set by the ε band shows its two bounds.
- The owner's block highlighted on the map, with candidates listed apart.
- Comps as deed-grouped sales, beside the parcel's own last sale price ÷ assessor acres.
- An export button.

### Demo pack

- The cache pre-warmed for the demo parcel, the owner's parcels, and the comps radius.
- A neighboring parcel that shows an ε-band flag, in case the demo parcel shows none.
- A walkthrough script. See [Demo flow](#demo-flow).
- A recorded walkthrough under three minutes, so the demo can be seen without a meeting.
- The sample export for the demo parcel.

### Phase 0 deliverables

1. Service, config and tests, per the spec
2. Viewer
3. Demo pack
4. Shared: the recording and the sample export, with an offer of a live walkthrough

### Before recording or a live walkthrough

- Run `prewarm` the same day for the demo parcel and the ε-flag neighbor. Parcel answers expire after 24 hours.
- Run the fixture checks once against the live service.
- Keep `commercial_use: unconfirmed` for the demo. The withheld contact columns are part of the walkthrough; filled ones belong to Option B.

### Deferred

| Item | Where it would land |
| --- | --- |
| N>1 aggregates (defined, returned as null) | Option B |
| `maricopa_bulk` adapter | Option B |
| The real `regrid` adapter (Phase 0 ships the stub) | Option C |
| A permit checklist (Phase 0 ships the `permits` stub) | Option D |
| The IPaC species layer (Phase 0 ships the `species` stub), substations | Option E |
| Constraint overlays on the map, a hosted demo link | Option F |
| Parcel lineage, town-assessed states, new national datums, NHD's successor | The spec's [Deferred](interface-spec.md#deferred) list |

---

## After Phase 0: options

Nothing here is planned. Each option is something a team could ask for after seeing the demo, and each names what it needs from the team asking. Any one can come first. B uses A's corrections when A is done, and needs C for a list outside Maricopa. Phase 0 is complete on its own.

A team's thresholds, columns and parcel lists stay in files the team keeps, outside this repo. Work on a team's data runs on a machine the team approves.

| | Option | The team gets | It needs from the team | Rough effort |
| --- | --- | --- | --- | --- |
| A | Their thresholds | Verdicts and export columns that match their own screen | An hour with whoever owns the screening criteria | A day, if a spreadsheet row is a parcel |
| B | Their parcel list | The screen for every parcel on a list, in their columns | The list, their own call on each parcel, a commercial-use path for owner contacts, and an hour or two of review | About a week |
| C | Their counties | The same screen in the counties they work in | Which counties, and feed access if they license one | About a week per feed; 2–5 days per county without one |
| D | A permit checklist | A cited checklist of the permits one jurisdiction requires | A few hours of a permitting lead's review | 1–2 weeks per jurisdiction |
| E | One more layer | One more check, from a source they name | Which one | Days |
| F | Handover to their engineers | The service running in their environment and GIS portal, with docs and a code walkthrough | A GIS or software contact for a few hours a week, and a place to run it | 2–4 weeks, depending on their deployment and security review |

Rough effort is an estimate. It gets confirmed when an option is scoped.

### A. Their thresholds

- Walk the demo parcel with whoever owns the screening criteria. Correct each threshold and each export column.
- Settle whether a spreadsheet row is a parcel or a project site. If it is a site, the projection moves to one row per site, and B's aggregates come with it.
- Ship threshold set `1.0.0`, with corrected values tagged `confidence: customer`, and a projection that matches their spreadsheet.

### B. Their parcel list

- Turn on the N>1 aggregates the spec already defines.
- Add a batch runner for lists longer than the route's 50-parcel cap.
- Read large lists from the Assessor's bulk files (`maricopa_bulk`) rather than the live service.
- Deliver the export, plus the parcels where the screen and the team's own call disagree.
- Owner contacts need a commercial-use path first: the team's licensed feed, or a commercial-purpose request with the Assessor.
- A list outside Maricopa needs C first.

### C. Their counties

- **Through a licensed feed.** One adapter behind the parcel port, then one region file per county. The spec already maps Regrid; another vendor gets its own mapping table. Through Regrid, comps cannot group multi-parcel deeds and `jurisdiction` is empty; both say so in caveats.
- **County by county.** One adapter per county's public assessor service, where there is no feed.
- Each region file sets the county's CRS, APN pattern, parcel error, data terms, and whether sale prices are public. In non-disclosure states such as Utah, comps read `unknown`.

### D. A permit checklist

- Research the permitting path for one jurisdiction the team names.
- Encode it as a checklist keyed on facts the dossier already carries: jurisdiction, zoning, land status, flood, wetlands, streams.
- Cite the ordinance or agency page behind every item, and tag each with `confidence`, like the thresholds.

### E. One more layer

- Candidates: listed species and critical habitat (USFWS IPaC, already stubbed), substations (from the same archived HIFLD release as the lines), county zoning where the county publishes it, or a check the team names.
- Most are one module of an existing layer kind.

### F. Handover to their engineers

- Deploy the service where the team runs services.
- Publish parcels and dossiers to their GIS portal (ArcGIS Enterprise or similar), so the constraint layers they already host sit under the same click.
- Connect to their land system if they want screen results beside parcel status. Workflow state stays in that system.
- Walk their engineers through the code and docs.

### If several are wanted

A then B is the smallest useful pair. C and D widen coverage. F fits once the team knows what it wants to keep.

Outside this tool entirely: interconnection queue position, and layout and yield modelling. See design.md [Non-goals](design.md#non-goals).

---

## Demo flow

1. Open the map on the demo parcel.
2. Click it. Each dossier row fills in with a verdict and its source.
3. Open a row the ε band flagged. Show the two bounds and the error figures that produced them.
4. Open comps. Show the deed-grouped price per acre beside the per-parcel figure.
5. Open the owner's portfolio. Show the block the parcel sits in, and the candidates kept apart.
6. Export. Show the contact columns withheld, with the reason in the Flags column.
7. End on what isn't there: species and permits read `not_evaluated`, by name.

## Cost

- Phase 0 runs on free public data and a laptop.
- A team adopting it would carry a parcel feed license if it uses one, hosting, and any commercial-purpose data fees.
- Every upstream is a free public service with no uptime guarantee. The cache covers the demo; production would keep local copies of what it depends on.
