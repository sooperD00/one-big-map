# Design

Why One Big Map is shaped the way it is.

**What belongs in this file.** Arguments. Decisions and what they cost. Anything still true after a field is added or a layer is removed.

**What belongs in [`interface-spec.md`](interface-spec.md).** Field names, types, enums, signatures, file formats.

---

## The problem

Land analysts screen sites for utility-scale renewable projects by hand. They open a county GIS viewer, an assessor search, an elevation map and a spreadsheet, and they copy an APN between them. The spreadsheet is the real product.

The work is real and the people doing it stay. The copying and the arithmetic should not be theirs.

## Who this is for

| Reader | What they need |
| --- | --- |
| The engineer building it | Object shapes, so each adapter gets written once |
| A development director evaluating it | Evidence that every answer carries its own provenance |
| A GIS team that might adopt it | A service boundary they can wire into an existing portal |

## Three commitments

### 1. Every layer returns a self-describing record, never a bare value

A layer answers with its value, units, verdict, source, method and caveats. A consumer that wants only the verdict takes the verdict. A consumer that wants to argue with the verdict has what it needs to do so.

This is what makes a spreadsheet column set a projection rather than a schema. Which columns appear, in what order, in what units, is configuration over records that already exist.

### 2. The parcel source is a plug, not a dependency

The engine takes parcel geometry and attributes as input and never owns the source.

The demo plugs in Maricopa County's free public service. Production plugs in whatever feed the customer already licenses. Adopting this service does not mean re-buying data an organization already pays for.

This also resolves the licensing problem rather than papering over it. Maricopa's terms prohibit download for commercial intent absent a sublicensing agreement, which is survivable for evaluation and not for production. Because the source is a port, production swaps the adapter instead of renegotiating the architecture.

### 3. Judgment lives in config, not code

What counts as too steep is a decision belonging to a land analyst, not to a function. Thresholds sit in a versioned file an SME can read, argue with, and change without touching Python.

Every answer records which threshold set produced its verdict. A verdict is reproducible or it is not evidence.

Each rule carries a `confidence`, and most of them currently say `guess`. That is the point rather than an embarrassment. A tool that displays its assumptions as assumptions invites correction, and correction from someone who does this work daily is the fastest route to a threshold set worth having. A tool that hides them is asking to be trusted on nothing.

## The problem underneath all three

These layers were compiled from different surveys, at different dates, at different resolutions, and they disagree about where things are.

Parcel polygons arrive in State Plane. The slope raster is 10 m cells. FEMA flood boundaries carry positional error in the tens of metres. Transmission centrelines are a 2022 compilation with no published accuracy at all. Overlay them without tracking the disagreement and you get answers that look precise and are not.

Reconciling maps that disagree, and pricing that disagreement, is the whole job.

### The worked case: what "in a flood zone" means

Three percent of a parcel overlaps a FEMA Zone A polygon. Is the parcel in a flood zone?

There is no answer without two more numbers: how much of the parcel, and how well the boundary is known. On a 40-acre parcel, a 3% overlap is a strip about 12 m wide. The overlap is smaller than the error bar that produced it.

Saying yes is wrong. Saying no is wrong. The answer is `flag` with the arithmetic attached.

**Why buffer rather than widen the threshold.** A wider threshold hides the disagreement inside a number. Buffering the constraint polygon by its own stated error and checking whether the verdict flips surfaces the disagreement as a boolean the UI can render and the export can carry. The analyst sees that the answer changed under the source's own accuracy figure, which is the fact they need.

### Why area math never happens in EPSG:4326

A degree of longitude in Buckeye is about 88 km and a degree of latitude is about 111 km. Treating degrees as a planar unit produces acreage that is wrong by a factor depending on latitude.

Web Mercator (EPSG:3857) is the more dangerous mistake, because it looks like metres. It inflates area by roughly the square of the secant of latitude, about 1.8x at 33° north. A parcel screening tool that reports 1,800 acres for a 1,000-acre parcel will be believed for exactly as long as it takes someone to check.

### Why acreage is reported twice

The assessor's figure is a legal-record number. The computed figure is geometric. They disagree, and reconciling them silently discards a finding: a gap above a couple of percent usually means the parcel was split, merged, or re-surveyed and one of the two records has not caught up.

## Why `unknown` and `unavailable` are different verdicts

`unknown` is a property of the world. The National Wetlands Inventory has genuinely not mapped this quad, so somebody has to walk it. That is a line item in a diligence budget.

`unavailable` is a property of our Tuesday. IPaC timed out. That is a retry.

A screening tool that prints a grey dash for both teaches its users to ignore grey dashes.

`not_applicable` is rarer than it looks. It means the question is meaningless for this parcel, not that the answer is favourable. A parcel with no federal land nearby scores `pass` on the federal land layer.

## Why there is no single overall verdict

A dossier reports the worst verdict across layers only alongside the count of layers that produced it.

One `fail` on a layer with 50 m positional error is not the same finding as one `fail` on an assessor record. A single red dot claims they are.

## Why two timestamps

`source_date` and `fetched_at` answer different questions. Transmission geometry fetched this morning from a 2022 dataset is fresh in cache and four years stale in fact. A UI showing one timestamp shows the wrong one.

The same reasoning puts a geometry hash in the cache key. Assessors re-draw parcels; a split or merge produces new geometry under a familiar APN, and a cache keyed on APN alone serves an answer about land that no longer exists in that shape.

## Why `rule` is a string

The consumer needs to display *why*, not re-execute it. Keeping the fired rule as text means the export, the tooltip and the audit log all say the same sentence.

## Why trustee variants are not merged

Owner rollup is only as good as the name match, and matching is where it goes wrong quietly.

`SMITH JOHN TR` and `SMITH JOHN` are different counterparties in a land deal. A rollup that merges them hands an analyst a total acreage that does not correspond to a single negotiation, which is the only number the rollup exists to produce.

Near-misses are returned as `candidates`, in a separate list the UI shows as unconfirmed. The system proposes; the analyst confirms.

**Largest contiguous block** is the number that decides whether a portfolio is interesting. Utility-scale solar needs contiguous acreage, not scattered acreage. An owner holding 3,000 acres in one block is a different prospect from an owner holding 3,000 acres in forty strips, and only one of them is a single negotiation.

## Why `permits` ships empty

It is the layer a developer would value most and the only one with no queryable source. Building it means encoding jurisdiction rules by hand, which is a research project rather than an adapter.

MVP returns `unknown` with the jurisdiction named. The slot is visible and honestly empty, which is a better answer than a slot that is quietly missing.

## Why the viewer is disposable

The deliverable is the service. It returns GeoJSON and JSON and can be wired into an existing ArcGIS Enterprise portal without adopting any of the front end.

Scoping the pitch at the service boundary also solves an organizational problem. A contractor proposal that threatens an in-house GIS team dies quietly. One that hands them a component they would otherwise have to build gets sponsored.

## How the column set gets corrected

The projection file is a guess, assembled from what a developer named in conversation plus the report structure published by commercial screening tools. It has not been confirmed by anyone who keeps the real spreadsheet.

**Show it wrong and ask what is missing.** A director will correct a draft in five minutes and cannot produce one in under an hour, because producing one means going to a land analyst and opening a file he does not own. Correction is the cheap ask. Generation is the expensive one.

### The one open question that is not cosmetic

Is a row in their spreadsheet a parcel, or a project site made of many parcels?

If it is a site, parcel is not the primary entity, and retrofitting that is expensive. The dossier endpoint therefore accepts a set of parcels from the start, N=1 being the common case and the only one demoed. Aggregate fields are defined in the spec and stubbed in the implementation. About an hour of work that removes the only structural dependency on the answer.

Everything else lands in YAML.

## Demo posture

Pre-warm the cache for the demo area. Live calls to six public services take seconds, some of them unpredictable seconds, and the species screen is asynchronous.

Then say out loud that it is pre-warmed, and let the seams show generally: this layer is live, this one is cached, this one is stubbed because the data costs money. A demo that hides its latency invites the question later, and answering it later costs more credibility than volunteering it now.

The goal is a scoping conversation, not a sale.

## Non-goals

| Excluded | Why |
| --- | --- |
| Workflow state (parcel status, contact log, assignment) | This is the contract, not the demo. It is also where an incumbent land system already lives |
| Interconnection queue position | No clean public source. The utility owns it |
| Permit requirement engine | No queryable source. See above |
| Multi-county support | Every county is its own schema. County two is the cost driver, not the features |
| Auth, multi-user, persistence beyond cache | The demo has one user |
| Layout and yield modelling | A solved commercial problem. Out of scope permanently |

## Open questions

- [ ] Is their spreadsheet row a parcel or a project site?
- [ ] Which parcel feed do they license today?
- [ ] What does their existing land application *not* do for them?
- [ ] Solar, storage, or both? Decides which threshold sets ship
- [ ] Is 1,000 contiguous acres the right minimum, or is it project-size dependent?
