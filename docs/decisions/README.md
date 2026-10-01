# Architecture Decision Records

Short entries documenting key technical decisions. Dated, with rationale and alternatives
considered. One record per file, `adr-<NNN>-<short-name>.md`. Numbers are identity: they are
assigned once, never reused, and never renumbered, so anything may cite a record by its ID.

Start a new record by copying [adr-000-adr-template.md](adr-000-adr-template.md), which carries
the house format and the rules for numbering one.

| ADR | Title | Status | Date |
|-----|-------|--------|------|
| 001 | [How Sprints Are Planned, Tracked and Closed](adr-001-planning-system.md) | Accepted | 2026-09-30 |
| 002 | [GeoPackage Snapshots Read with sqlite3 and Shapely](adr-002-geopackage-snapshot-reader.md) | Accepted | 2026-10-01 |
| 003 | [GDAL and PROJ from Wheels, Python from uv](adr-003-gdal-from-wheels.md) | Accepted | 2026-10-01 |
