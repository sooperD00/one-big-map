# ADR-002: GeoPackage Snapshots Read with sqlite3 and Shapely

**Date**: 2026-10-01

**Status**: Accepted — built by [s-4b092b], planned

**Decision**: The service reads the GeoPackage snapshots in `data/snapshots/` with the standard library's `sqlite3` and shapely, not pyogrio or any other GDAL binding. It strips each geometry blob's GeoPackage header before `shapely.from_wkb`. The `transmission` layer loads its lines once at startup, filtered to the region's `bbox` padded by the largest `search_radius_m`, into a shapely `STRtree` built in the region's measurement CRS.

**Why**:
- A GeoPackage is a SQLite file whose geometries are WKB behind a short header, so the standard library can read it.
- pyogrio would hide the header, but it bundles a full GDAL library to read one table.
- One load at startup and a spatial index keep the nearest-line lookups fast on every request.
- Nearest has to mean nearest in metres. At 33.7° N a degree of longitude is about 93 km and a degree of latitude about 111 km, so an index built in degrees picks the wrong line.

## Read a Snapshot

- Open the file read-only, `sqlite3.connect("file:<path>?mode=ro", uri=True)`, so nothing can change the bytes the pinned SHA-256 covers.
- Find the table and its geometry column in `gpkg_geometry_columns`, and the CRS from its `srs_id` in `gpkg_spatial_ref_sys`.
- Strip the header from every geometry blob, then hand the rest to `shapely.from_wkb`:

  | Bytes | Holds |
  | --- | --- |
  | 0–1 | `GP` |
  | 2 | Version, 0 for version 1 |
  | 3 | Flags. Bit 0: byte order of `srs_id` and the envelope (1 = little-endian). Bits 1–3: envelope indicator. Bit 4: empty geometry. Bit 5: extended type |
  | 4–7 | `srs_id` |
  | From 8 | Envelope: 0, 32, 48, 48 or 64 bytes for indicator 0 to 4. Its order is minx, maxx, miny, maxy, then z and m |

- Stop startup on an envelope indicator above 4 or on the extended type. Skip empty geometries.

## Load the Transmission Lines

- Load once at startup, never per request.
- Pad the region's `bbox` by the largest `search_radius_m` in metres, in the measurement CRS. Convert boxes between CRSs with pyproj's `transform_bounds`.
- Keep only the lines that intersect the padded box. Transform them to the measurement CRS (`always_xy=True`) and build the `STRtree` there.

**Consequences**:
- The project owns format handling GDAL would otherwise own. A snapshot built with a feature this reader doesn't handle stops startup instead of being read wrong.
- Every start pays for reading and indexing the region's lines.
- The reader expects one geometry table per file, which is what the rebuild steps in `data/snapshots/README.md` produce.

**Alternatives considered**:
- pyogrio, fiona or geopandas: each hides the header, and each bundles a full GDAL library.
- GDAL's own Python bindings (`osgeo`): they compile against Homebrew's GDAL and break on `brew upgrade` and on deploy ([h-9cdc9a]).
- Querying the file's R-tree index on each request: no startup load, but every request touches the file, and SQLite's R*Tree module is a compile-time option.
