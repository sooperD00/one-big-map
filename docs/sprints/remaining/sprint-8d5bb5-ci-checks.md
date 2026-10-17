# Continuous integration and standing checks

**ID**: `[s-8d5bb5]`
**Status**: planned
**Phase**: Phase 0 — "One Parcel, Every Answer"

Puts the code under Ruff and pyright, and runs them with the clean-clone check on every push, so a fresh copy of the repo proving itself stops being a manual step.

**Kind:** refactor for legs a and b, where the suite is the invariant: the test count before each leg is the count after it. Feature for leg c, which builds the workflow.
**Legs:** a Ruff → b pyright → c the CI workflow and the standing checks. A red suite after a blames a lint or format fix, after b a type fix, after c only workflow and planning files, since c changes no Python.
**Entry gate:** required `[s-faab97-a]` closed, with its review sealed, before leg a. Ruff's one-time reformat touches every Python file, and it must not land inside leg a's review commits.

**Why now** [s-faab97]'s legs b–e each add code. Every leg that lands before Ruff and pyright grows the reformat and the type-error backlog, and [s-8df673-b] already relies on pyright (D25), which no leg installs. Leg a's clean clone is checked by hand with `scripts/clean-clone.sh`, and nothing repeats it. This sprint runs between [s-faab97]'s legs a and b, which plan.md records.

## leg a — Ruff (refactor) --- planned

(Pulled from Housekeeping [h-2c3eb1], 2026-10-17. Found during [s-faab97-a], 2026-10-03.)

**Done when**
- [ ] `ruff` is a dev dependency, and `pyproject.toml` sets `[tool.ruff.lint] extend-select = ["I", "UP", "B", "DTZ"]`, keeping the formatter's defaults. `DTZ` flags naive datetimes, such as a bare `datetime.now()`, which the spec forbids (UTC, ending in `Z`).
- [ ] One commit runs `ruff format` over the tree and changes nothing else. Its hash is listed in `.git-blame-ignore-revs`, so the reformat never shares a diff with a real change.
- [ ] `uv run --locked ruff check` and `uv run --locked ruff format --check` are clean.
- [ ] `uv run --locked pytest -q` reports the same count as commit 0.

**Commits**
| # | | |
|---|---|---|
| 0 | ground truth | `uv run --locked pytest -q`'s count, recorded in the Landed note (artifact, not a commit) |
| 1 | the tool, by the maintainer | `uv add --dev ruff`: pyproject and `uv.lock` |
| 2 | config | `[tool.ruff.lint]` in pyproject |
| 3 | format only | `uv run ruff format`, and nothing else |
| 4 | blame | `.git-blame-ignore-revs` with commit 3's full hash |
| 5 | lint fixes | what `ruff check` reports, fixed by hand or with `--fix`, one commit per rule when there are many |

**Watch** Commit 1 is the maintainer's: `uv add` changes the lock, and stack-notes `uv.md`, "Declare and resolve in separate commits", says to commit pyproject apart from `uv.lock`. A commit holding pyproject without its lock fails `uv sync --locked`, so if they're split, the lock commit follows at once, before anything is tested.

**Watch** `.git-blame-ignore-revs` needs commit 3's hash, so commit 4 can't be written until 3 exists. A rebase after that changes the hash, so check the file still names a real commit before handoff: `git cat-file -t <hash>` prints `commit`.

**Watch** `ruff format` reflows code, not docstrings or comments. The D29 test pins the Situation table lines in `parcels/port.py`'s docstring, and the formatter leaves them alone. If it does change them, stop: the suite is the invariant.

## leg b — pyright (refactor) --- planned

(Pulled from Housekeeping [h-f7478e], 2026-10-17. Found during [s-faab97-a], 2026-10-03.)

**Done when**
- [ ] `pyright` is a dev dependency, running in its default `standard` mode, and `uv run --locked pyright` reports 0 errors.
- [ ] Every silenced error names its rule and a reason on its line: `# pyright: ignore[reportArgumentType]  # why`. `git grep -nE 'type: ignore|pyright: ignore($|[^[])' -- ':/src' ':/tests'` prints nothing.
- [ ] `uv run --locked pytest -q` reports the same count as leg a's.

**Commits**
| # | | |
|---|---|---|
| 1 | the tool, by the maintainer | `uv add --dev pyright`: pyproject and `uv.lock` |
| 0 | ground truth | after 1: `uv run --locked pyright`'s error count by rule, recorded in the Landed note (artifact, not a commit) |
| 2 | config | `[tool.pyright]` in pyproject, if the defaults need any |
| 3 | fixes | one commit per module or per rule, whichever names the cause better |

**Watch** Expect a backlog on code that already landed. Pyright catches what the leg a review found by hand in D11, a NumPy float passed where a `float` is declared. Fix each error, or silence it as the done-when says. An error that needs a design change is filed as its own item, never silenced to get to 0.

**Watch** The reviews already name part of the backlog. `tests/parcels/test_port.py` assigns to a frozen field on purpose, because that's what the test checks (parcel port review, N4). The parsed-spec tests read loosely typed `ast` nodes and `port.__doc__`, which is `str | None`. A NumPy scalar passed where a `float` is declared (layer answer review). An error a test makes on purpose is silenced with its rule and the reason, not rewritten.

**Watch** `strict` waits, because NumPy and shapely make it noisy. Pyright checks Pydantic models with no plugin. It's the engine inside VS Code's Pylance, so the editor and the command line agree.

**Watch** The PyPI package runs pyright's npm build, and fetches Node on its first run if none is installed. The first local run is slow, and needs the network.

## leg c — the CI workflow and the standing checks (feature) --- planned

(Pulled from Housekeeping [h-a211a0], 2026-10-17. Found during [s-faab97-a], 2026-10-03.)

**Done when**
- [ ] A workflow in `.github/workflows/` runs on every push and every pull request, on a Linux runner. It checks out, installs uv, runs `scripts/clean-clone.sh`, then `uv run --locked ruff check`, `uv run --locked ruff format --check` and `uv run --locked pyright`.
- [ ] CI's Python is uv-managed and comes from `.python-version`, the same as local (ADR-003). There's no setup-python step, and the script's uv-managed Python check passes in CI's log.
- [ ] CI runs on recorded fixtures only. It never uses the fixture harness's live mode ([s-8df673-a]), calls no upstream service, and needs no `OBM_CONTACT`. `git grep -nE 'secrets\.|OBM_' -- .github` prints nothing.
- [ ] On a throwaway branch, a commit that breaks one test runs red and the revert runs green. Both run URLs are in the Landed note, and the branch is deleted.
- [ ] `scripts/clean-clone.sh` stays as the local check. Its header says CI runs it too.
- [ ] `docs/sprints/sprint-template.md`'s Done-when list opens with one line: "`uv run pytest`, `uv run ruff check`, `uv run ruff format --check` and `uv run pyright` are clean." Each still-planned leg of [s-faab97] gets the same line. The other remaining sprints are planned in brief, so they pick it up from the template when they're planned in full.

**Commits**
| # | | |
|---|---|---|
| 1 | workflow | `.github/workflows/`, and the script's header line |
| 2 | proof | the red and green runs on a throwaway branch (artifact, not a commit on main) |
| 3 | standing checks | the template line, and the line in each planned leg of [s-faab97] |

**Watch** Use a Linux runner. 3.14 has wheels for the whole geo stack on Linux x86_64 ([s-faab97] leg a Decisions), and macOS minutes count 10× against a private repo's allowance.

**Watch** The checkout is shallow by default, and the script clones it again into `/tmp`. If that clone fails on the first run, fetch full history in the checkout step, rather than changing the script.

**Watch** A fresh checkout has the transmission snapshot only if it's committed. Otherwise the real-snapshot test in [s-faab97-d] has to skip when the file is missing, not fail.

**Watch** CI and a local run use the same uv-managed Python and the same lock, so pyright reports the same errors in both. If CI reports one that a local run doesn't, find out why before going further.

## Out of Scope
- Branch protection that makes these checks required on `main` → housekeeping, when it's wanted
- pyright `strict`, and Astral's ty → not planned. Revisit ty when it reaches 1.0; in beta, its diagnostics can change between any two versions
- Commit hooks → sprinter-kit's [s-2f14eb] designs them
- The kit version of this CI, which init installs in a new project → sprinter-kit's [s-fc4d9e]. The Ruff and pyright record → sprinter-kit's [s-319ddd], from [h-7da3ca]
