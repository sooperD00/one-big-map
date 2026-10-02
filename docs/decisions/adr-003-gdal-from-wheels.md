# ADR-003: GDAL and PROJ from Wheels, Python from uv

**Date**: 2026-10-01 (first filed the same day as housekeeping item [h-9cdc9a])

**Status**: Accepted

**Decision**: Project code gets GDAL and PROJ only from Python wheels that bundle them, and runs on a uv-managed Python pinned in `.python-version`. Homebrew's GDAL stays on development machines for manual runbook steps, and project code reads those steps' output files, never the tools.

**Why**:
- A `gdal` package built against Homebrew's GDAL breaks on `brew upgrade` and on deploy.
- Deploy images won't have Homebrew's binaries, such as `ogr2ogr` and `gdalinfo`.
- Wheels ship their own PROJ database, and the PROJ and GDAL environment variables would point them at a different one.
- Homebrew's Python changes version on `brew upgrade`.

## Get GDAL and PROJ in Code

- Use a wheel that bundles GDAL: `rasterio` for `slope`, or `pyogrio` or `geopandas` if a vector format ever needs GDAL. ADR-002 keeps the snapshot reader off GDAL entirely.
- When a specific format matters, check the bundled GDAL with `pyogrio.__gdal_version_string__` and `pyogrio.list_drivers()`.
- Never `pip install gdal` or `uv add gdal`. If the raw `osgeo` bindings seem necessary, stop and ask the maintainer.
- Never call `ogr2ogr`, `gdalinfo` or any other Homebrew binary from project code, subprocesses included.
- Never set `PROJ_DATA`, `PROJ_LIB` or `GDAL_DATA` anywhere: shell profile, `.env` or code.

## Run Python

- Use a uv-managed Python pinned in `.python-version`, never Homebrew's.
- `pyproject.toml` sets `[tool.uv] python-preference = "only-managed"`. Homebrew's Python is the same minor version as the project's, and under uv's default preference uv would use it when no managed one is installed.

## Do Manual Conversions by Hand

- A conversion with Homebrew's tools is a runbook step the maintainer runs, written down next to its output, the way `data/snapshots/README.md` does for the transmission snapshot.
- Code reads the output file, not the tool.

**Consequences**:
- A machine can hold several GDALs at once: Homebrew's, and one inside each wheel. Their versions drift apart, which is why the snapshot README records the GDAL that built the file.
- Code can read only the formats its wheels' GDAL builds include.

**Alternatives considered**:
- `pip install gdal` against Homebrew's GDAL: breaks on `brew upgrade` and on deploy.
- Calling Homebrew's binaries from code: deploy images won't have them.
