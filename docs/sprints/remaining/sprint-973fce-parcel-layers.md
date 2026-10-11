# Ownership, portfolio and comps layers

**ID**: `[s-973fce]`
**Status**: planned
**Phase**: Phase 0 — "One Parcel, Every Answer"

Answers `ownership`, `owner_portfolio` and `comps` from the parcel port, checked against the demo parcel's recorded deed.

**Kind:** feature. The import graph orders the commits; the owner layers and `comps` import nothing from each other.
**Legs:** each adds one class of thing a red suite can blame: owner matching, then sales grouping.
- a — `ownership` and `owner_portfolio`: the acreage-gap caveat, the matched/candidate split with Levenshtein distance, contiguous blocks within `contiguity_gap_m` + 0.5 m, and the block verdict.
- b — `comps`: the sales query around the centroid with its acreage floor, deed grouping through `get_by_deed`, the drop rules and their caveats, the median, and `subject_sale`, with the spec's check of deed 20220509878 at $1,494.96 an acre.

**Entry gate:** required:
- [s-faab97-a], [s-faab97-b], [s-faab97-c], [s-faab97-d] and [s-faab97-e] before leg a: the models, owner normalization and the match key, distances in the measurement CRS, the threshold and region files, and the layer protocol with its rule text.
- [s-8df673-b] before leg a: the demo Parcel each layer answers about, from its recorded fixture.
- [s-8df673-c] before leg a for `get_by_owner`, and before leg b for `get_recent_sales` and `get_by_deed`, each with its recorded fixtures.

**Why now** Two of the demo's three seams live here: comps grouped by deed, and the owner's block with its candidates kept apart. The three layer sprints can run in any order. This one goes first because it reads only the parcel port, so it answers about the real demo parcel from the fixtures [s-8df673] records, with no new upstream.

**Decision** (2026-10-01): `comps` finds its sales through parcels of at least `min_parcel_acres`, newest sale first. Measured on the live service the same day, the demo parcel's comps box held 7,464 recent sales, over the 5,000 cap, and 759 with the floor at 5 acres. The change has landed in the spec's [Parcel source port](../../interface-spec.md#parcel-source-port), [Adapter: `maricopa`](../../interface-spec.md#adapter-maricopa), [`comps`](../../interface-spec.md#comps) and [Threshold file format](../../interface-spec.md#threshold-file-format), with the reason in design.md's [Why comps group by deed](../../design.md#why-comps-group-by-deed).

**Watch**
- (legs a and b) When `ctx.parcels` raises `SourceUnavailable`, the `unavailable` answer carries the exception's message as a caveat, unchanged, and `method` is `request failed: SourceUnavailable`. Test it with a fake source that raises (D30).
- (leg b) Drop a deed group whose `get_by_deed` page comes back truncated, and count it in the "groups were dropped" caveat. A partial page undercounts the deed's acres and overstates its price per acre. Test it with a fake source that returns `truncated=True` for one deed (D31).
- (leg b) `sale_date` inside `sales` and `subject_sale` is a `YYYY-MM-DD` string. `detail` holds JSON values only, so a `date` is rejected when the answer is built (D11).
