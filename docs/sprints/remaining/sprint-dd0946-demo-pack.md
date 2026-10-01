# Demo pack

**ID**: `[s-dd0946]`
**Status**: planned
**Phase**: Phase 0 — "One Parcel, Every Answer"

Produces what lets someone see Phase 0 without a meeting: the ε-flag neighbor, a warm cache, the sample export, the walkthrough script and the recording.

**Decision** (2026-10-01):
- Commit `docs/demo/script.md` and the demo APN list, `docs/demo/apns.csv`, with the header `apn,role` and roles such as `demo` and `epsilon_neighbor`. Keep the recording and the sample export in a gitignored `demo/out/`; the export regenerates from the cache.
- The walkthrough script says: "If the pre-flight fails, show the recording."
