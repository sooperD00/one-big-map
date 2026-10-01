# Housekeeping

Work with no sprint yet.

IDs are identity, not order: nothing here is renumbered, and the count is what matters. Past
about fifty unassigned items, hold a planning session before adding features.

<!-- One item per bullet, with a generated ID and the dated line that says where it came from:
- [ ] [h-<id>] What the work is, why it waits, and where it would land.
      (From [s-<id>]'s Out of Scope, YYYY-MM-DD.)
Delete this comment when the first item lands. -->

- [ ] [h-e136d2] kit: scan's "tags in use" counts the 9cf8b9 examples in the handbook and ADR template. Skip 9cf8b9, or skip code spans like the other checks do.

- [ ] [h-9cdc9a] GDAL on this machine: Homebrew GDAL is installed on the Mac mini for manual CLI steps only (download a file, convert it, done). Project code never depends on it. Read this before planning any leg that installs or uses GDAL.
      - Get GDAL in code through wheels that bundle it (`pyogrio`, `geopandas`, `rasterio`). If a specific format matters, check `pyogrio.__gdal_version_string__` and `pyogrio.list_drivers()`.
      - Do not `pip install gdal` or `uv add gdal`. It compiles against brew's GDAL and breaks on `brew upgrade` and on deploy. If raw `osgeo` seems necessary, stop and ask Nicole.
      - Do not call `ogr2ogr`, `gdalinfo`, or any other brew binary from project code (subprocess included). Deploy images won't have them.
      - Do not set `PROJ_DATA`, `PROJ_LIB`, or `GDAL_DATA` anywhere: shell profile, `.env`, or code. Wheels ship their own PROJ database.
      - Use a uv-managed Python pinned in `.python-version`, never brew's Python (the gdal formula pulls in `python@3.14`).
      - Manual conversions are runbook steps Nicole runs. Code reads the output file, not the tool.
- [ ] [h-31274e] Set `snapshots.transmission.path` and `snapshots.transmission.sha256` in `config/app.yaml`
- [ ] [h-37b121] kit: Say which Kind demo or release prep takes, and whether a leg inside a feature sprint can be an investigation. A demo pack's commits follow a chain of artifacts (demo APN → warm cache → sample export → script → recording), not an import or consumer graph, and its last leg is a human recording. Spike/investigation is sprint-level and quarantined in `test-vehicles/`, though Kind is defined per leg. Here [s-dd0946] runs as `feature`, and its search for the ε-flag neighbor is a feature leg whose throwaway script is never committed.
      (Found in Phase 0 planning, 2026-10-01.)
- [ ] [h-f5c195] kit: ADR-001's "Order and re-order" said `plan.md` "holds one table", but `plan.md` holds two, Order and Completed, and the handbook describes the completed log itself. Fixed in one-big-map's copy of ADR-001; the handbook template needs the same wording.
      (Found in Phase 0 planning, 2026-10-01.)
- [ ] [h-e0e988] Purge a prospective customer's name from git history before this repo goes public. It sits in the docs of every commit from a4c0aa2 to 6e6fdb1, though no commit message or PR text names it. It waits because the repo is private with no forks, and because a rewrite alone won't finish the job: PRs #1–3 keep refs to the old commits, and only GitHub Support can remove those. Lands at go-public time: rewrite every ref with `git filter-repo --replace-text`, then push the result to a fresh public repo, or force-push here and ask Support to drop the PR refs. Every hash from a4c0aa2 on changes, so re-clone other checkouts and fix any notes that cite hashes. Last step before publishing: run the names check from [h-35b068] over the tree and the rewritten history, or `git log -S` each name on the private list by hand if the kit doesn't have the check yet. The demo parcel stays: it's public Assessor data, and without the name nothing ties it to anyone.
      (Found in Phase 0 planning, 2026-10-01.)
- [ ] [h-35b068] kit: Add a check for names that must not ship (prospects, customers, the people at them, personal addresses), and have `init` remind a greenfield repo to set it up on day one. The list can't live in the repo, since it would publish the names it protects, so `scan` should read it from a file outside the repo. It should search history as well as the working tree (`git log -S`), so a leak is caught while history is a few commits long and a rewrite costs nothing. one-big-map's spec carried a prospect's name for 12 commits before planning caught it; see [h-e0e988].
      (Found in Phase 0 planning, 2026-10-01.)
