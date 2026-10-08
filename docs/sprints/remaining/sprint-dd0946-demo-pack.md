# Demo pack

**ID**: `[s-dd0946]`
**Status**: planned
**Phase**: Phase 0 — "One Parcel, Every Answer"

Produces what lets someone see Phase 0 without a meeting: the ε-flag neighbor, a warm cache, the sample export, the walkthrough script and the recording.

**Kind:** feature, by agreement. No Kind fits demo prep exactly, and [h-37b121] asks the kit about it. The commits follow the artifact chain, each built from the one before: the APN list, the warm cache and sample export, the script, the recording.
**Legs:** each adds one class of thing that can go wrong: which parcels and what the cache holds, then the script and its pre-flight, then the recording.
- a — find the ε-flag neighbor, as a feature leg whose output is one APN, with the throwaway search script never committed. Then write `docs/demo/apns.csv`, pre-warm the demo set, and produce the sample export into the gitignored `demo/out/`.
- b — `docs/demo/script.md`: the Demo flow's seven steps, and a pre-flight that pre-warms the same day, runs the fixture checks once against the live service, confirms `commercial_use: unconfirmed`, and says "If the pre-flight fails, show the recording." Then a rehearsal. Also redraw the contract's import graph as `docs/contract-import-graph.svg`, link it under the README's System heading, and add it to the README's repo tree. It is the picture to point at when someone asks how the code hangs together: one box per module of `src/onebigmap/contract/`, an arrow from each importer down to what it imports, drawn bottom-up, with the packages that import the contract as one box each on top. Draw only the imports that fix the build order, and let each box list its own. Take them from `git grep -nE '^(from|import) onebigmap' -- ':/src'` on the day, since the graph changes with every leg. A first drawing, of seven modules on 2026-10-08, is in the maintainer's notes, and is out of date by design.
      (From the dossier.py review, 2026-10-08. It waits for this sprint because the graph goes stale until the code stops moving.)
- c — record the walkthrough, under three minutes, into `demo/out/`. The leg ends with it ready to send; sending it is the maintainer's.

**Entry gate:** required:
- [s-2dd81c-c] and [s-8fc4a3-b] before leg a: `prewarm`, and `/export` for the sample export.
- [s-7188b8-a], [s-7188b8-b] and [s-7188b8-c] before leg b: the viewer the walkthrough runs in.
- [s-8df673-a] and [s-8df673-c] before leg b: the fixture checks, and the switch that runs them against the live service.

**Why now** Phase 0 ends here: the recording and the sample export are what gets shared, with the offer of a live walkthrough. Its one clock is inside the sprint: parcel answers expire after 24 hours, so the pre-warm and the recording happen on the same day.

**Decision** (2026-10-01):
- Commit `docs/demo/script.md` and the demo APN list, `docs/demo/apns.csv`, with the header `apn,role` and roles such as `demo` and `epsilon_neighbor`. Keep the recording and the sample export in a gitignored `demo/out/`; the export regenerates from the cache.
- The walkthrough script says: "If the pre-flight fails, show the recording."
