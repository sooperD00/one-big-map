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
| Data period | 2025-02-19 |
| Files used | `transmission-lines-1-geojson.zip` (37.7 MB), `metadata.xml` (30 KB) |
| Coverage | United States, lines from 69 kV to 765 kV |
| Catalog entry | https://portal.datarescueproject.org/datasets/hifld-open-transmission-lines/ |

### Record

Fill this in when the file is built. Anyone rebuilding the file should get the same hash.

| | |
| --- | --- |
| Downloaded on | _(date)_ |
| Downloaded by | _(name)_ |
| GDAL version | _(output of `ogr2ogr --version`)_ |
| Feature count | _(from step 4)_ |
| Latest `SOURCEDATE` | _(from step 4; becomes the layer's `source_date`)_ |
| SHA-256 | _(from step 5; also in `config/app.yaml`)_ |

### Steps to rebuild

Run from the repo root. Needs GDAL (`brew install gdal` on a Mac).

1. Open the DataLumos URL above. Download `transmission-lines-1-geojson.zip` and `metadata.xml`. The site may ask you to sign in with a free ICPSR account.
2. Unzip the GeoJSON into a scratch folder outside the repo.
3. Convert it to a GeoPackage. Keep the whole country; it's small, and it already covers other counties.
   ```
   ogr2ogr -f GPKG data/snapshots/hifld-transmission-lines.gpkg <scratch>/<file>.geojson -nln transmission_lines
   ```
4. Check the result.
   ```
   ogrinfo -so data/snapshots/hifld-transmission-lines.gpkg transmission_lines
   ogrinfo data/snapshots/hifld-transmission-lines.gpkg -sql "SELECT MAX(SOURCEDATE) FROM transmission_lines"
   ```
   Expect a feature count in the tens of thousands and these fields: `VOLTAGE`, `VOLT_CLASS`, `OWNER`, `STATUS`, `SOURCEDATE`, `SUB_1`, `SUB_2`. They may be lowercase; the service matches field names case-insensitively.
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
