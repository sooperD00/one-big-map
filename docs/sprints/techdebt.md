# Tech Debt

Deferred work, probably for a while. Anything that turns out to be needed soon belongs in a sprint
or in Housekeeping, not here.

IDs are identity, not order: nothing here is renumbered, and the count is what matters.

- [ ] [t-4db246] The User-Agent contact is a personal address. It lives outside the repo in `OBM_CONTACT` (see the spec's App config format), so nothing needs scrubbing, but every public service the build queries sees it. Worth doing once a Gargoyle Labs domain exists: set `OBM_CONTACT` to a project address there.
      (Found in Phase 0 planning, 2026-10-01.)
- [ ] [t-7cab9c] kit: package the kit and the stack notes as one Claude Code plugin. Slash
      commands /sprint-new, /leg-handoff and /sprint-close, the stack notes available to
      every session without --add-dir, and the private-words check and a future linter as
      hooks. One install per machine in place of two clones, an alias and per-repo setup.
      Wait until both have settled: a second project has run on the kit, a review has
      promoted its kit: and stack: items, and the note format has stopped changing.
      Packaging before then freezes the shape of one project. (Raised while setting up
      stack-notes, 2026-10-02.)
- [ ] [t-dd2089] Guard the public repos against private words: a shared pre-commit hook, a CI
      check, and the agent rule. The plan, with checklists, is private-words-guard.md in
      ~/repos/privacy. Until it lands, nothing but care keeps a private name (a client, this
      project, a host) out of stack-notes, sprinter-kit and application-pipeline, and agents
      commit to them from more than one place. Decide D3 first: whether agents may push to
      a public repo at all. (Raised while setting up stack-notes, 2026-10-02.)
- [ ] [t-8d530b] A parcel with swapped lon/lat validates anywhere east of 90°W. The contract's
      bounds catch a swap only when the true longitude is beyond ±90°, which pushes the
      swapped latitude out of range. Maricopa sits near −112°, so the demo is safe, and the
      spec pins axis order at every ArcGIS boundary (`f=geojson`, `inSR=4326`,
      `always_xy=True`; see the spec's ArcGIS REST conventions). Worth doing once a region
      east of 90°W or a non-ArcGIS adapter (`regrid`, bulk downloads) arrives: give that
      adapter a fixture test that every vertex of its recorded parcels falls inside the
      region's `bbox`. A swap is a code bug that flips every record, so one fixture catches
      it. Bulk downloads take axis order from each file's `.prj`, so check those per parcel
      at runtime too. Point the field guide's Geometry section at the guard. (Found in the
      geojson.py review, 2026-10-03.)
- [ ] [t-ac0171] Log upstream field drift in parcel adapters. Extra keys can't reach a Parcel:
      adapters request an explicit `outFields` list and map fields by name, and the contract
      rejects an extra key loudly. The quiet failure is a mapped field that comes back empty
      for every record after an upstream change, which the adapter maps to null without
      complaint. Worth doing before a second county or a long-running deployment: count nulls
      per mapped field per page in the adapter, and log a warning when a usually-filled field
      is null across a whole page. (Raised in the test_parcel.py review, 2026-10-05.)
- [ ] [t-b6ac9f] kit: the reviewer and the coder are the same model, so their errors are
      correlated. A fresh review session removes anchoring on the plan, but not the
      blind spots the two share from training: a mistake the model makes while writing
      code is one it is likely to accept while reading it. Today's checks that don't share
      those blind spots are a human blind read before each file, the spec, and the
      standing tools (ruff, pyright, the test suite). Learn how much this matters before
      choosing a fix:
      - [x] At each COMPARE, record who found each finding: human, the review agent, the 
      spec, or a tool. -> added to review prompt.
      - When a bug escapes a leg that was marked done, record which of them could have
        caught it, and why none did.
      - After a few legs, decide from that record whether high-stakes legs get a
        reviewer from a different model, or more checks that use no model at all
        (property-based tests, mutation testing).
      Done when the process names what makes a leg high-stakes, and what reviews it.
      (Raised while designing the review prompt, 2026-10-05.)
- [ ] [t-06dd86] A frozen contract model still lets `detail` and `caveats` change in place. `frozen=True` stops assignment to a field, not edits inside a dict or list the field holds, so `answer.caveats.append(...)` succeeds and no validator runs. Nothing edits an answer in place today: a layer builds one and hands it on, and [s-2dd81c] carries a Watch to build a new record when it sets `from_cache` and `stale`. Worth doing if an in-place edit ever ships a record that breaks its own rules: type `caveats` as `tuple[NonEmptyStr, ...]` and hand out `detail` through a read-only mapping. Both change what every layer passes in, so they wait for a reason.
      (Found in the answer.py review, 2026-10-06.)
- [ ] [t-30b755] A CSV export can't carry the dossier's `threshold_digest` or `region_digest`. No projection path reaches a field of the Dossier itself: `parcel.*` reads the Parcel, `<layer>.*` reads a LayerAnswer, and the reserved paths are `_.caveats` and `_.flags`. That is on purpose. The CSV is a view, and the JSON dossier is the record two runs are compared by (design.md, commitment 3). `<layer>.threshold_set` and `<layer>.layer_version` are valid columns already. Worth doing when someone asks for provenance in the spreadsheet: add reserved paths such as `_.threshold_digest` and `_.region_digest` to the spec's Column projection format, and have the projection loader accept them.
      (Decided in the answer.py review, D15a, 2026-10-06.)
- [ ] [t-056c84] Hold `aggregate` to its dossier. Today the model checks its shape only, so two 640.48-acre parcels validate with a total of 5.0 acres or `distinct_owners: 99`. When Option B turns aggregates on: each field must equal the value derived from `parcels` and `answers`, comparing the two acre totals with `math.isclose` rather than `==`; both totals get `gt=0` and `Unit.ACRES`, like Parcel's acreages; and the spec's aggregate table gains the sentence `worst_verdict` already has: "if present, they must equal the derived values." It waits because Phase 0 always returns `aggregate: null`, and Option A may change what a row is. Lands with Option B.
      (Found during [s-faab97-a], 2026-10-08.)
- [ ] [t-f12e55] Write the merge rule for point and bbox lookups across adapters. The spec's Routing paragraph says the results "are merged" but not whether `limit` applies per adapter or to the merged result, how `truncated` combines, or what happens when two adapters return the same parcel. It waits because the demo loads one adapter, so the rule has no caller. Lands before a second adapter loads in one process, likely with Option C: put the rule in the spec's Routing paragraph and test it in [s-8df673] with two fake adapters.
      (Found during the [s-faab97-a] parcel port review, 2026-10-10.)
