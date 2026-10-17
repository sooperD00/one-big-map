# Sprint Plan

How all of this works — the vocabulary, the rules, and what to do at each step — is
[ADR-001](../decisions/adr-001-planning-system.md). Read that once; this file is the live state.
Work with no sprint yet waits in [housekeeping.md](housekeeping.md), and deferred work in
[techdebt.md](techdebt.md).

LLM MODEL = Claude Opus 5.5 Max Effort

## Phases

Delivery milestones, each designed in [implementation-plan.md](../implementation-plan.md).

[Phase 0 — "One Parcel, Every Answer"](../implementation-plan.md#phase-0--one-parcel-every-answer)

## Order

Top-down. `NNN` stays empty until a sprint closes, and then records the order it was actually
done in. Re-order by moving a row: no sprint file changes when the order does.

| NNN | id | name | status | depends on | reading list |
|-----|----|------|--------|------------|--------------|
| | `[s-faab97]` | [Engine foundation](remaining/sprint-faab97-foundation.md) | in progress | — | [leg a](../reading/reading-list-for-faab97-a.txt), 2026-10-01 |
| | `[s-8d5bb5]` | [Continuous integration and standing checks](remaining/sprint-8d5bb5-ci-checks.md) | planned | [s-faab97-a] | — |
| | `[s-8df673]` | [Parcel data source](remaining/sprint-8df673-parcel-source.md) | planned | [s-faab97] | — |
| | `[s-973fce]` | [Ownership, portfolio and comps layers](remaining/sprint-973fce-parcel-layers.md) | planned | [s-faab97] [s-8df673] | — |
| | `[s-b13a25]` | [Flood, wetlands and land-status layers](remaining/sprint-b13a25-overlap-layers.md) | planned | [s-faab97] [s-8df673] | — |
| | `[s-4b092b]` | [Streams, transmission and slope layers](remaining/sprint-4b092b-proximity-raster-layers.md) | planned | [s-faab97] [s-8df673] | — |
| | `[s-2dd81c]` | [Dossier assembly and cache](remaining/sprint-2dd81c-dossier-cache.md) | planned | [s-faab97] [s-8df673] [s-973fce] [s-b13a25] [s-4b092b] | — |
| | `[s-8fc4a3]` | [HTTP API and CSV export](remaining/sprint-8fc4a3-api-export.md) | planned | [s-faab97] [s-973fce] [s-2dd81c] | — |
| | `[s-7188b8]` | [Demo viewer](remaining/sprint-7188b8-viewer.md) | planned | [s-8fc4a3] | — |
| | `[s-dd0946]` | [Demo pack](remaining/sprint-dd0946-demo-pack.md) | planned | [s-8df673] [s-2dd81c] [s-8fc4a3] [s-7188b8] | — |

**depends on** names required entry gates only. Each sprint file carries the full gate line,
recommended gates included, pointing at the leg that owns the work. Anything not named here may
be reordered freely.

**Between legs.** `[s-8d5bb5]` runs between `[s-faab97]`'s legs a and b. That's a deliberate exception: ADR-001 lets
only an ASAP sprint go between another sprint's legs, and no clock outside the repo is running. The reason is
that Ruff, pyright and CI guard every leg that lands after them, and each leg that lands first grows the reformat
and the type-error backlog. (Decided 2026-10-17.)

**ASAP** on a row means a clock outside this repo is running, which ADR-001 defines. It runs
next, behind only the sprint in flight.

Whatever a `[SPRINT-<id>-CLEANUP]` marker names has to exist in this table — which is why a
parked sprint still gets a row and an ID.

A **reading list** is linked with the date it was written. Where the row and the file disagree,
the file wins. One list per leg, and only for the sprint in progress or already finished.

## Completed

| NNN | id | name | handoff |
|-----|----|------|---------|

The counter starts at 001.
