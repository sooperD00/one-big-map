# Data snapshots

Pinned copies of source files the service reads from disk. The build never downloads these. If a file named in `config/app.yaml` is missing, or its SHA-256 doesn't match, startup stops.

The data files are not in git (see `.gitignore`). This README records where each one came from and how to rebuild it byte for byte.

## `hifld-transmission-lines.gpkg`

Electric power transmission lines from HIFLD Open, the Department of Homeland Security's public infrastructure data portal. HIFLD Open shut down on 2025-08-26. This file comes from the last public release, preserved by the Data Rescue Project and archived on DataLumos, a public archive run by ICPSR at the University of Michigan.

Read by the `transmission` layer. See `interface-spec.md`, Layer registry › `transmission`.

### Source

| | |
| --- | --- |
| Archive | DataLumos project 240591, version V1 |
| URL | https://www.datalumos.org/datalumos/project/240591/version/V1/view |
| Archive published | 2025-11-24 |
| HIFLD export date | 2025-02-19 |
| Files used | `transmission-lines-1-geojson.zip` (37.7 MB), `metadata.xml` (30 KB) |
| Coverage | United States, lines from 69 kV to 765 kV |
| Catalog entry | https://portal.datarescueproject.org/datasets/hifld-open-transmission-lines/ |

### Record

Fill this in when the file is built. Anyone rebuilding the file should get the same hash.

A rebuild with the same GDAL version and the step 3 command reproduces this hash. With a different GDAL version, compare the feature count and latest SOURCEDATE instead.

| | |
| --- | --- |
| Downloaded on | 2026-10-01 |
| Downloaded by | sooperD00 |
| GDAL version | GDAL 3.13.3 "Iowa City", released 2026/08/13 _(output of `ogr2ogr --version`)_ |
| Feature count | 94,619 _(from step 4)_ |
| Geometry | MultiLineString, no empty geometries |
| Latest `SOURCEDATE` | 2024-09-26 _(from step 4; becomes the layer's `source_date`)_ |
| Lines with no usable VOLTAGE | 14,248 (15%) _(from step 4)_ |
| SHA-256 | `14a36263ef75317d0878f3d7bcc84029231104f2752cd424c9e3b9faf30e7681` _(from step 5; also in `config/app.yaml`)_ |

### Steps to rebuild

Run from the repo root. Needs GDAL (`brew install gdal` on a Mac).

0. `brew install gdal`. **GDAL** (Geospatial Data Abstraction Library) is the open-source C/C++ library almost all mapping software uses to read, write, and convert geographic data. The universal adapter of the GIS world: one API in front of hundreds of file formats. Reads nearly anything (with driver plug-ins), reprojects, converts between formats, and crosses between the halves (polygons <-> grid).

| Half | Data type | Plain words | Example |
|---|---|---|---|
| GDAL proper | **raster** | a grid of pixels, each holding a value | elevation, satellite imagery, land cover |
| OGR | **vector** | geometry: points, lines, polygons with attributes | parcel boundaries, roads, transmission lines |

This install is for the manual steps below. [ADR-003](../../docs/decisions/adr-003-gdal-from-wheels.md)
says how the project's own code gets GDAL, separately from it.

1. Open the DataLumos URL above. Download `transmission-lines-1-geojson.zip` and `metadata.xml`. The site may ask you to sign in with a free ICPSR account.
2. Unzip the GeoJSON into a scratch folder outside the repo.
3. Convert it to a GeoPackage. Keep the whole country; it's small, and it already covers other counties.
   ```
   ogr2ogr -f GPKG data/snapshots/hifld-transmission-lines.gpkg <scratch>/<file>.geojson \
  -nln transmission_lines -nlt MULTILINESTRING -overwrite \
  --config OGR_CURRENT_DATE 2025-02-19T00:00:00Z
   ```
`-nlt MULTILINESTRING` gives the layer one geometry type. The source mixes line types, and `PROMOTE_TO_MULTI` leaves the layer typed as Unknown. `OGR_CURRENT_DATE` pins the timestamp GeoPackage writes, so the hash is repeatable.
4. Check the result.
   ```
   ogrinfo -so data/snapshots/hifld-transmission-lines.gpkg transmission_lines | grep -E "Geometry:|Feature Count"

   ogrinfo data/snapshots/hifld-transmission-lines.gpkg -sql "SELECT ST_GeometryType(geom) AS t, COUNT(*) AS n FROM transmission_lines GROUP BY t"

   ogrinfo data/snapshots/hifld-transmission-lines.gpkg -sql "SELECT MAX(SOURCEDATE) FROM transmission_lines"

   ogrinfo data/snapshots/hifld-transmission-lines.gpkg -sql "SELECT COUNT(*) FROM transmission_lines WHERE VOLTAGE IS NULL OR VOLTAGE <= 0"
   ```
   Expect `Multi Line String`, 94,619 features, a single MULTILINESTRING row, and a latest `SOURCEDATE` of 2024-09-26.
5. Hash it.
   ```
   shasum -a 256 data/snapshots/hifld-transmission-lines.gpkg     # macOS
   sha256sum data/snapshots/hifld-transmission-lines.gpkg         # Linux
   ```
6. Copy `metadata.xml` here as `hifld-transmission-lines.metadata.xml`.
7. Set `snapshots.transmission.path` and `snapshots.transmission.sha256` in `config/app.yaml`, and fill in the Record table above.

### Known limits

- Frozen at the 2025-02-19 data period. Lines built or retired since then are not reflected.
- No published positional accuracy. The spec assumes 50 m.
- Some lines have a missing or placeholder `VOLTAGE`. The spec never counts those as qualifying lines.
- Substations are a separate HIFLD dataset and are not included here.
