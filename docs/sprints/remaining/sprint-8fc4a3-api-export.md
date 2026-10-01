# HTTP API and CSV export

**ID**: `[s-8fc4a3]`
**Status**: planned
**Phase**: Phase 0 — "One Parcel, Every Answer"

Serves `/dossier`, `/portfolio`, `/parcels` and `/export` exactly as the spec's HTTP table describes them, including the projection-driven CSV that withholds contact columns.

**Decision** (2026-10-01): spec edits, made before the routes are coded.
- Each `/portfolio` block carries `parcels: [{apn_raw, apn_normalized}]` in place of `apns`, so the viewer joins on `apn_normalized` and displays `apn_raw`.
- In Phase 0, `/parcels` and `/portfolio` need the live parcel source and return 503 without it. Only `/dossier` falls back to the cache; the demo's pre-flight covers the other two.
