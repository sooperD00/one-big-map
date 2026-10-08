# Dossier assembly and cache

**ID**: `[s-2dd81c]`
**Status**: planned
**Phase**: Phase 0 — "One Parcel, Every Answer"

Assembles one dossier across all eleven layers under the spec's timeouts, caches parcels and answers in SQLite with stale-on-error, and pre-warms from the command line.

**Kind:** feature. The import graph orders the commits: the assembler and the cache import only what earlier sprints built, and startup wiring imports everything, so it comes last.
**Legs:** each adds one class of thing a red suite can blame: orchestration, persistence, wiring.
- a — the assembler, on fake layers: each requested Parcel fetched through the port, every layer run on it concurrently under the per-layer and dossier timeouts, `unavailable` for whatever misses them, verdict counts, worst verdict, `aggregate: null` and `assembled_at`.
- b — the SQLite cache: both tables and their keys, freshness lifetimes, the never-cache rules, served records keeping `fetched_at`, stale-on-error setting `from_cache` and `stale` with the caveat, a parcel cache in front of the port, and the spec's rule that a row failing validation is a miss and is refetched, with a test.
      (Pulled from Housekeeping, 2026-10-03.)
- c — startup wiring and `prewarm`:
  - load the configs, and build the adapters and the eleven-layer registry
  - run the checks that need registries: distance thresholds against `search_radius_m`, projection layer paths against `documented_keys`, region against adapter coverage, and the snapshot hash
  - pad the region `bbox` for `transmission`, and read ArcGIS metadata under [s-8df673]'s failure rule
  - then `python -m onebigmap prewarm`, which stores every answer and Parcel it touches

**Entry gate:** required:
- Every leg of [s-faab97] before leg a: the models and verdict helpers, the geometry hash, the config loaders and digests, and the layer protocol.
- [s-8df673-a], [s-8df673-b] and [s-8df673-c] before leg c: the metadata reads, the `maricopa` adapter with county routing and the coverage check, and the queries `prewarm` exercises.
- Every leg of [s-973fce], [s-b13a25] and [s-4b092b] before leg c: the nine live layers whose documented keys, search radii and snapshot loader the wiring checks and builds.

**Why now** This is where eleven answers become one dossier, and where the demo's resilience lives: the cache, stale-on-error and `prewarm` keep a slow or failing upstream off the screen. The API, the viewer and the demo pack all wait on it.

**Watch**
- (leg b) The contract models are strict and forbid unknown keys, so a field added to `LayerAnswer` or `Parcel` later (as `stale` was) makes every row written before it fail to load. A cache that raises on such a row turns a schema change into an outage. Read rows with `model_validate_json`, catch `ValidationError`, and refetch. Test it with a row written before a field was added.
- (leg c) The projection loader resolves the unit of every exported layer float path, from the layer's `units` for `value` and from the documented-key types for `detail`, and stops startup on a float path with no unit. Integer paths need no unit (D3).
- (leg a) The assembler fills the Dossier's `threshold_digest` and `region_digest` from the loaded files, the same two values the cache key uses (D15). An `unavailable` answer it builds for a layer that missed its timeout carries that layer's `version` in `layer_version`, and a null `rule` (D12).
- (leg b) Set `from_cache` and `stale` by building a new record: `LayerAnswer.model_validate({**answer.model_dump(), "from_cache": True, ...})`. Never `model_copy(update=...)`, which skips every validator: it returns `stale: true` beside `from_cache: false` with no error, and its `detail` and `caveats` are the cached original's own objects. `frozen` stops assignment only, so appending the stale caveat to `answer.caveats` in place edits the cached answer too. Build a new list.
- (leg b) The record rejects an `unavailable` answer with `from_cache: true` (D13), so a cache that stored one would fail when it read the row back. Stubs have no such guard, because the record holds no layer kind.
- (leg a) The Dossier holds `parcels` and `answers` as tuples (D20). Collect answers in a list while the layers run, then build the Dossier once, with `tuple(...)`. A list is rejected, and nothing can be appended to a built Dossier. The Dossier also rejects parcels from two counties, and a parcel that appears twice (D17, D18).
