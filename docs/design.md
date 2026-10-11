# Design

Why One Big Map is shaped the way it is.

**What belongs in this file.** Arguments. Decisions and what they cost. Anything still true after a field is added or a layer is removed.

**What belongs in [`interface-spec.md`](interface-spec.md).** Field names, types, enums, signatures, file formats.

---

## The problem

Land analysts screen sites for utility-scale renewable projects by hand. They open a county GIS viewer, an assessor search, an elevation map and a spreadsheet, and they copy an APN between them. The spreadsheet is the real product.

The work is real and the people doing it stay. The copying and the arithmetic should not be theirs.

The clock on that work is the interconnection queue. FERC's model procedures ask for evidence of site control over at least 90% of a large generator's site when the request is filed, and over all of it when the facilities study agreement is signed (Order No. 2023). So the land comes first. A developer who knows a week sooner which parcels are worth an option starts securing them a week sooner, and a constraint found before the first call to an owner is cheap to act on.

What the analyst gets back is a dossier: every layer's answer about the parcels they asked for, the thresholds that judged them, and a count of the verdicts. It has the same shape for every parcel, so everyone who has to read one learns to read it once.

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

This also resolves the licensing problem rather than papering over it. The Maricopa Assessor publishes its data free, and Arizona law treats public records used with an expectation of monetary gain, direct or indirect, as commercial-purpose records. That is survivable for evaluation and not for production. Because the source is a port, production swaps the adapter instead of renegotiating the architecture.

### 3. Judgment lives in config, not code

What counts as too steep is a decision belonging to a land analyst, not to a function. Thresholds sit in a versioned file an SME can read, argue with, and change without touching Python.

Every answer records which threshold set produced its verdict. A verdict is reproducible or it is not evidence.

Each answer names the layer version that produced it, and each dossier names its threshold and region files by digest, so two saved dossiers can be compared without the cache. A CSV export is a view. It carries only the columns its projection names, so the JSON dossier is the record two runs are compared by.

Each rule carries a `confidence`, and all of them currently say `guess`. That is the point rather than an embarrassment. A tool that displays its assumptions as assumptions invites correction, and correction from someone who does this work daily is the fastest route to a threshold set worth having. A tool that hides them is asking to be trusted on nothing.

## The problem underneath all three

These layers were compiled from different surveys, at different dates, at different resolutions, and they disagree about where things are.

Maricopa's parcel polygons arrive in Web Mercator. The slope raster is 10 m cells. FEMA flood boundaries carry positional error in the tens of metres. Transmission centrelines come from a pinned snapshot of a discontinued federal dataset with no published accuracy at all. Overlay them without tracking the disagreement and you get answers that look precise and are not.

Reconciling maps that disagree, and pricing that disagreement, is the whole job.

### The worked case: what "in a flood zone" means

Three percent of a parcel overlaps a FEMA Zone A polygon. Is the parcel in a flood zone?

There is no answer without two more numbers: how much of the parcel, and how well the boundary is known. On a 40-acre parcel, a 3% overlap is a strip about 12 m wide. The overlap is smaller than the error bar that produced it.

Saying yes is wrong. Saying no is wrong. The answer is `flag` with the arithmetic attached.

**Why an ε band rather than a wider threshold.** A wider threshold hides the disagreement inside a number. The ε band moves the constraint boundary by the known error in both directions and checks whether the verdict flips. (An ε band, also called a Perkal band, is the standard name for a strip of width ε on each side of an uncertain line.)

Both directions matter. Growing the flood polygon asks whether the overlap could be larger. Shrinking it asks the worked case's real question: could the overlap be zero? A test that only grows the polygon can never discover that a 12 m strip might not exist.

The parcel boundary has its own error. Assessor maps are drawn for taxation, not survey. Independent errors add in quadrature, so ε is the square root of the sum of the two squared errors.

A flip surfaces as a boolean the UI can render and the export can carry. The analyst sees that the answer changed under the sources' own accuracy figures, which is the fact they need.

### Why area math never happens in CRS84 or Web Mercator

A degree of longitude in Buckeye is about 93 km and a degree of latitude is about 111 km. Treating degrees as a planar unit produces acreage that is wrong by a factor depending on latitude.

Web Mercator (EPSG:3857) is the more dangerous mistake, because it looks like metres. It inflates area by the square of the secant of latitude, about 1.45x at the demo parcel (33.7° N). Maricopa's own parcel service makes the mistake available: its `Shape_Area` field for the demo parcel, a 640-acre section, holds 928 acres' worth of Web Mercator square metres. A parcel screening tool that reports 928 acres for a 640-acre section will be believed for exactly as long as it takes someone to check.

Datum shifts are the smaller problem. NAD83 and WGS 84 differ by 1–2 m in Arizona, below every layer's positional error, so the spec leaves datum transformations to server and PROJ defaults. Area, overlap and buffers depend on relative position, and both inputs pass through the same transform.

### Why slope is computed locally

The elevation service can compute slope itself, but it stores elevation on a Web Mercator grid, where horizontal distances are stretched by the secant of latitude. Unless its slope function corrects for that, every slope reads low by a factor of cos 33.7°, about 17%, and a true 5% grade reads 4.2%.

Exporting a 10 m elevation grid in the region's CRS and computing slope locally removes the question. The grid is small: a 640-acre section is about 160 cells on a side.

### Why acreage is reported twice

The assessor's figure is a tax-roll number. The computed figure is geometric. They disagree, and reconciling them silently discards a finding: a gap above a couple of percent usually means the parcel was split, merged, or re-surveyed and one of the two records has not caught up. On the demo parcel they agree to 0.1%.

## Why `unknown`, `unavailable` and `not_evaluated` are different verdicts

`unknown` is a property of the world. FEMA has not determined the flood hazard here (Zone D), so somebody has to study it. That is a line item in a diligence budget.

`unavailable` is a property of our Tuesday. The flood service timed out. That is a retry.

`not_evaluated` is a property of the build. No source is wired for this question here yet. That is a roadmap item, and the demo says so out loud.

A screening tool that prints a grey dash for all three teaches its users to ignore grey dashes.

`info` is the fourth kind of answer that is not a pass or a fail. Ownership and comps have answers and no threshold. They inform a decision; they don't grade one.

`not_applicable` is rarer than it looks. It means the question is meaningless for this parcel, not that the answer is favourable. A parcel with no federal land nearby scores `pass` on the land status layer.

## Why there is no single overall verdict

A dossier reports the worst verdict across layers only alongside the count of layers that produced it.

One `fail` on a layer with 50 m positional error is not the same finding as one `fail` on an assessor record. A single red dot claims they are.

The worst verdict ranks only `pass`, `flag` and `fail`. An unanswered question is not a better or worse answer. It is a different kind of row.

## Why two timestamps

`source_date` and `fetched_at` answer different questions. Transmission geometry fetched this morning from a discontinued dataset is fresh in cache and years stale in fact. A UI showing one timestamp shows the wrong one.

An answer served past its cache lifetime, because its source failed, says so in a field, `stale`, not only in a caveat. The UI has to show it, and a fact read out of a caveat's wording turns that wording into a hidden contract.

The same reasoning puts a geometry hash in the cache key. Assessors re-draw parcels; a split or merge produces new geometry under a familiar APN, and a cache keyed on APN alone serves an answer about land that no longer exists in that shape.

## Why `rule` is a string

The consumer needs to display *why*, not re-execute it. Keeping the fired rule as text means the export, the tooltip and the JSON all say the same sentence.

The threshold file holds numbers and lists, not expressions. SMEs edit numbers; they should not have to learn a grammar, and a parser would be its own project. Each layer renders the comparison it made into the `rule` sentence.

Rounding never reverses an order. It can only make two different numbers print the same, so rule text adds digits exactly when that happens. Verdicts stay on full precision. Evaluated on rounded values, a flood share under 0.0005 (up to 0.32 acres of a 640-acre section) would print `0.000` and pass `== 0`, and a change to a display format could change a verdict without a new threshold version.

`rule` is the comparison that decided the verdict. Which features entered the comparison is in `method`. The 115 kV floor decides which lines count, not how far is too far.

When a proximity layer finds nothing inside its search radius, the rule prints `>=` between the radius and the threshold. The threshold loader allows a threshold equal to the radius, and `>` would then print a false line.

## Why layers come in kinds

Six of the nine live layers ask one of three geometric questions. How much of the parcel lies inside a polygon? How far is the parcel from a line? What does a raster say inside it? Each question gets one implementation, and the ε band lives in two of them rather than in five copies.

A new layer of an existing kind is a module of constants: a service URL, fields, a category mapping, an error figure. Critical habitat, for example, would be an overlap layer.

The three parcel layers are the exception. Each asks something different of the parcel source, so each is its own module.

## Why trustee variants are not merged

Owner rollup is only as good as the name match, and matching is where it goes wrong quietly.

`SMITH JOHN TR` and `SMITH JOHN` are different counterparties in a land deal. A rollup that merges them hands an analyst a total acreage that does not correspond to a single negotiation, which is the only number the rollup exists to produce.

Near-misses are returned as `candidates`, in a separate list the UI shows as unconfirmed. The system proposes; the analyst confirms.

Blank and redacted owners are excluded from matching for the same reason. Maricopa has 3,746 parcels with no owner name. Matched as a string, they would form the county's largest landowner.

**Largest contiguous block** is the number that decides whether a portfolio is interesting. Utility-scale solar needs contiguous acreage, not scattered acreage. An owner holding 3,000 acres in one block is a different prospect from an owner holding 3,000 acres in forty strips, and only one of them is a single negotiation.

A parcel's own verdict follows the block that contains it, since that block is the one a deal on this parcel would assemble. The largest block is reported beside it for the portfolio view.

## Why comps group by deed

An assessor record carries the price of the deed that last transferred the parcel. When one deed transfers many parcels, every parcel on it shows the whole price.

The demo parcel is one of 61 parcels on a $50,000,000 deed covering 33,446 acres. Read per parcel, it sold for $78,125 an acre. The deed says $1,495. Grouping sales by recording number is what an appraiser does by hand, and without it the comps column is wrong by a factor of 52.

Two limits stay visible on every answer. A deed's acreage comes from the parcels whose last sale is still that deed, so a parcel resold or split since drops out and the price per acre reads high. Candidate sales come from a query limited to recent sales of parcels of at least `min_parcel_acres`, newest first, so house lots can't fill the sample. If the cap is still hit, the answer says so. A deed whose parcel list comes back cut off at the cap is dropped, because a partial list would understate its acres and overstate its price per acre.

## Why `permits` ships empty

It is the layer a developer would value most and the only one with no queryable source. Building it means encoding jurisdiction rules by hand, which is a research project rather than an adapter.

MVP returns `not_evaluated` with the jurisdiction named. Maricopa's parcel record supplies it: the demo parcel is in Buckeye. The slot is visible and honestly empty, which is a better answer than a slot that is quietly missing.

## Why a region file

Everything that changes between counties lives in one file: which adapter serves the county, what its APNs look like, which CRS measures it, how accurate its parcel lines are, whether its sale prices are public, what its data terms allow, and the box its parcels sit in.

A region is one county. APN formats, parcel accuracy and data terms all change at the county line, so a file holding two counties would need exceptions inside it.

That box is the extent of the parcels, not the county outline or the measurement CRS's area of use. It bounds what can be screened, so local data loads only what a screen can reach. Maricopa's county line runs a little south of any parcel, and a CRS's area of use can be far larger than the region it measures.

County two is a new region file and, at worst, a new adapter. Utah is a non-disclosure state. Its region file sets `sale_prices_public: false`, and comps answers `unknown` there without anyone writing code.

## Why a dossier is one county

A dossier names one region file by its digest, and a region is one county, so every parcel in a dossier is in that county. Every route works in one county too. The rule can be loosened later without harm, because every dossier saved before then would still validate. Tightening it later would reject saved dossiers, so it is tight from the start.

## Why the licensed stub is a national feed

The plug commitment says production plugs in whatever feed the customer licenses. A national feed turns "county two is the cost driver" into a configuration change.

Regrid publishes its schema, so the stub's field mapping can be written and checked today. Its own fields already make the splits this contract makes: formatted and unformatted parcel numbers, source-provided and computed acreage. CoreLogic, the previous stub, rebranded as Cotality in 2025 and does not publish its schema.

Which feed a customer licenses is still an open question. The stub exists to show the port, not to pick the vendor.

## Why the export respects source terms

The on-screen dossier is an evaluation. A CSV of owner names and mailing addresses is an outreach list, which is the use data terms are written about.

Maricopa's terms are unsettled, not hostile. The Assessor publishes its datasets free, and formal requests use either a Non-Commercial Purpose or a Commercial Purpose form. Its Data Sharing page says shared data may not be used for commercial gain or profit. A.R.S. 39-121.03 counts anticipated monetary gain, direct or indirect, as a commercial purpose. An inquiry on whether this prototype needs a Commercial Purpose request (form FOR-025) is open, so the region file says `unconfirmed`.

The export fills contact columns only when the region's terms permit commercial use. When a licensed feed arrives, or a data provider confirms commercial use, one value in the region file changes.

The JSON routes are not gated. They serve a single-user viewer, and the gate sits on the file that leaves the building. If the service is ever opened to more than one user, the gate moves onto the JSON routes too.

Caveats are not contact columns. They reach the export's Flags column whatever the region's terms say, so nothing that could hold a name goes into one. An adapter's error message becomes a caveat, which is why it never carries request parameters: an owner search carries a name.

## Why the viewer is disposable

The deliverable is the service. It returns GeoJSON and JSON and can be wired into an existing ArcGIS Enterprise portal without adopting any of the front end.

Scoping the pitch at the service boundary also solves an organizational problem. A contractor proposal that threatens an in-house GIS team dies quietly. One that hands them a component they would otherwise have to build gets sponsored.

## How the column set gets corrected

The projection file is a guess, assembled from what a developer named in conversation plus the report structure published by commercial screening tools. It has not been confirmed by anyone who keeps the real spreadsheet.

**Show it wrong and ask what is missing.** A director will correct a draft in five minutes and cannot produce one in under an hour, because producing one means going to a land analyst and opening a file he does not own. Correction is the cheap ask. Generation is the expensive one.

Each number's unit is declared by the code that produces it, so a column an analyst adds is formatted from a declared fact, not from its name.

### The one open question that is not cosmetic

Is a row in their spreadsheet a parcel, or a project site made of many parcels?

If it is a site, parcel is not the primary entity, and retrofitting that is expensive. The dossier endpoint therefore accepts a set of parcels from the start, N=1 being the common case and the only one demoed. Aggregate fields are defined in the spec and stubbed in the implementation. About an hour of work that removes the only structural dependency on the answer.

Everything else lands in YAML.

## Demo posture

Pre-warm the cache for the demo area. Live calls to six public services take seconds, some of them unpredictable seconds. Parcel-layer answers expire after 24 hours, so pre-warm on the day of the demo. With `serve_stale_on_error` on, a source that drops mid-demo leaves the cached answer on screen, marked as stale.

Then say out loud that it is pre-warmed, and let the seams show generally: this layer is live, this one is cached, this one is stubbed because the data costs money. A demo that hides its latency invites the question later, and answering it later costs more credibility than volunteering it now.

The seams worth showing on purpose: a verdict flipped to `flag` by the ε band, comps grouped by deed, and contact columns withheld under the parcel source's terms. Each one tells the audience how the tool will behave on their own data.

The goal is a scoping conversation, not a sale.

## Non-goals

| Excluded | Why |
| --- | --- |
| Workflow state (parcel status, contact log, assignment) | Out of scope for the demo. It is also where an incumbent land system already lives, so any work here would connect to that system rather than replace it |
| Interconnection queue position | No clean public source. The utility owns it |
| Permit requirement engine | No queryable source. See above |
| Multi-county data | Each county-direct adapter is its own schema, so county two is the cost driver. The seams exist (region file, adapter coverage), and a national licensed feed makes county two a config file |
| Auth, multi-user, persistence beyond cache | The demo has one user |
| Layout and yield modelling | A solved commercial problem. Out of scope permanently |

## Open questions

- [ ] Is their spreadsheet row a parcel or a project site?
- [ ] Which parcel feed do they license today?
- [ ] What does their existing land application *not* do for them?
- [ ] Solar, storage, or both? Decides which threshold sets ship
- [ ] Is 1,000 contiguous acres the right minimum, or is it project-size dependent?
- [ ] Does a county road break a contiguous block, or does the block cross the right-of-way? Sets `contiguity_gap_m`
- [ ] What minimum transmission voltage matters for a project this size? Sets `min_voltage_kv`
