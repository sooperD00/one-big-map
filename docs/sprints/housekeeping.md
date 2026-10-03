# Housekeeping

Work with no sprint yet.

IDs are identity, not order: nothing here is renumbered, and the count is what matters. Past
about fifty unassigned items, hold a planning session before adding features.

<!-- One item per bullet, with a generated ID and the dated line that says where it came from:
- [ ] [h-<id>] What the work is, why it waits, and where it would land.
      (From [s-<id>]'s Out of Scope, YYYY-MM-DD.)
Delete this comment when the first item lands. -->

- [ ] [h-e136d2] kit: scan's "tags in use" counts the 9cf8b9 examples in the handbook and ADR template. Skip 9cf8b9, or skip code spans like the other checks do.

- [ ] [h-37b121] kit: Say which Kind demo or release prep takes, and whether a leg inside a feature sprint can be an investigation. A demo pack's commits follow a chain of artifacts (demo APN → warm cache → sample export → script → recording), not an import or consumer graph, and its last leg is a human recording. Spike/investigation is sprint-level and quarantined in `test-vehicles/`, though Kind is defined per leg. Here [s-dd0946] runs as `feature`, and its search for the ε-flag neighbor is a feature leg whose throwaway script is never committed.
      (Found in Phase 0 planning, 2026-10-01.)
- [ ] [h-f5c195] kit: ADR-001's "Order and re-order" said `plan.md` "holds one table", but `plan.md` holds two, Order and Completed, and the handbook describes the completed log itself. Fixed in one-big-map's copy of ADR-001; the handbook template needs the same wording.
      (Found in Phase 0 planning, 2026-10-01.)
- [ ] [h-e0e988] Purge a prospective customer's name from git history before this repo goes public. It sits in the docs of every commit from a4c0aa2 to 6e6fdb1, though no commit message or PR text names it. It waits because the repo is private with no forks, and because a rewrite alone won't finish the job: PRs #1–3 keep refs to the old commits, and only GitHub Support can remove those. Lands at go-public time: rewrite every ref with `git filter-repo --replace-text`, then push the result to a fresh public repo, or force-push here and ask Support to drop the PR refs. Every hash from a4c0aa2 on changes, so re-clone other checkouts and fix any notes that cite hashes. Last step before publishing: run the names check from [h-35b068] over the tree and the rewritten history, or `git log -S` each name on the private list by hand if the kit doesn't have the check yet. The demo parcel stays: it's public Assessor data, and without the name nothing ties it to anyone.
      (Found in Phase 0 planning, 2026-10-01.)
- [ ] [h-35b068] kit: Add a check for names that must not ship (prospects, customers, the people at them, personal addresses), and have `init` remind a greenfield repo to set it up on day one. The list can't live in the repo, since it would publish the names it protects, so `scan` should read it from a file outside the repo. It should search history as well as the working tree (`git log -S`), so a leak is caught while history is a few commits long and a rewrite costs nothing. one-big-map's spec carried a prospect's name for 12 commits before planning caught it; see [h-e0e988].
      (Found in Phase 0 planning, 2026-10-01.)
- [ ] [h-a8f367] kit: Plan commit order at most, never commit content, and only in the sprint file. The reading-list template's WHAT YOU ARE DOING asks for "<N> commits, in this order: <what it does>", and the example plans them down to commands (`uv python pin 3.12`, `git rm`). That repeats the sprint file's Commits table in a second home and plans decisions the coding session should make. Proposed: the reading list points at the sprint file, adding only what changed since the plan and any commit to slow down on; ADR-001 says a Commits table gives order at graph-node granularity, and only where the Kind makes the order a safety property or it isn't obvious: migration and bugfix, not refactor or upgrade.
      (Found in Phase 0 planning, 2026-10-01.)
- [ ] [h-d82de3] kit: the handbook should send planning sessions to the stack notes. "Plan a
      sprint" says nothing about gotchas that recur across projects, so a planning session
      never reads them and they never reach a sprint's Watches. The reading list can only
      carry what the Watches hold. Add to "Plan a sprint": "Read the stack notes for each
      tool a leg touches, and copy each gotcha that applies into that leg's Watches, at the
      commit where it bites. Cite the note's file and heading." In the kit, the notes'
      location becomes a blank or an init option (~/repos/stack-notes is my path, not
      everyone's), and the leg template's stack-notes read stays as the coding-side catch
      for tools the plan missed. (Raised while setting up the first coding leg, 2026-10-02.)
- [ ] [h-a2bebd] kit: the handbook should define the stack: prefix beside kit:. A tool gotcha
      found mid-leg goes in housekeeping.md as [h-<id>] stack: <tool> — <gotcha>, written
      for a public repo (no project names, paths or data). The leg keeps going; the gotcha
      waits for a review, where it moves into ~/repos/stack-notes in the note format and
      its line in the project is cleared. The kit review already greps for kit:; it adds
      `grep -n '] stack:' ~/repos/*/docs/sprints/housekeeping.md` and handles both in one
      sitting. Where it lands in the kit: one bullet under "Housekeeping and tech debt" in
      the handbook, the format line in interface-spec.md, and the grep in README's
      "Changing the kit". (Raised while setting up stack-notes, 2026-10-02.)
- [ ] [h-26f14e] stack: sqlmodel-alembic — verify the ".exec() vs .execute()" note before a Watch
      relies on it. The note says async sessions only have .execute(). That holds for
      SQLAlchemy's AsyncSession (sqlalchemy.ext.asyncio), but SQLModel ships its own
      AsyncSession (sqlmodel.ext.asyncio.session), which is believed to have .exec(). Check
      which one this project imports, confirm the method against the installed SQLModel
      version, then mark the note verified with that version, or correct it. Do this before
      the first leg that writes async database code. (Raised while seeding stack-notes,
      2026-10-02.)
- [ ] [h-723c72] kit: rename reading lists from .txt to .md. One decision comes first: the .txt
      extension is deliberate. The handbook's "Reading lists" section says "Keep the .txt
      extension. Prompt material is .txt here, and sessions are told not to read .txt
      unless a list is handed to them deliberately", and every prompt's read guard leans on
      that rule. A .md list loses that protection, so first choose what replaces it: a path
      rule ("never open docs/reading/ unless the prompt names the file") in the handbook
      and in every prompt guard. Then rename and repoint everything, in one leg:
      - sprinter-kit: the handbook's "Reading lists" section and its layout block,
        templates/docs/reading/reading-list-template.txt, interface-spec.md (Files table,
        plan.md row format), SKILL.md, README, design.md, and the example list in
        examples/ (keep the copy verbatim; rename only, and say so in examples/README)
      - each adopting project: its handbook copy, docs/reading/*, and the links in plan.md
        (one-big-map now; application-pipeline's ADR-021 if it follows)
      - the private devlog repo: every prompt's guard and read list, and leg-template.txt
      Find them all with:
        grep -rnE 'reading-list|\.txt' ~/repos/sprinter-kit ~/repos/one-big-map ~/repos/<devlog>
      Done when that grep shows no reading-list .txt reference outside quoted history, and
      each prompt's guard names the replacement rule. (Raised while setting up the first
      coding leg, 2026-10-02.)

- [ ] [h-7c2af2] [s-2dd81c] should carry the Cache rule "A row that fails validation is treated
      as a miss and refetched" (interface-spec.md, Cache, Rules) as a done-when item with a
      test. The contract models forbid unknown keys and are strict, so any later field added
      to LayerAnswer or Parcel (as `stale` was) makes rows written before it fail to load;
      a cache that raises on them turns a schema change into an outage. Read rows with
      `model_validate_json`, catch `ValidationError`, and refetch. Filed here rather than
      written into [s-2dd81c] because this session can't read that sprint file. (Raised in
      [s-faab97-a] planning, 2026-10-02.)

- [ ] [h-7b2adc] Leg e of [s-faab97] needs a Watch: "Build `LayerContext.now` with
      `onebigmap.contract.utc_now()`." Datetimes in the contract truncate to whole seconds,
      so a `ctx.now` taken from the clock carries microseconds and a stub's
      `fetched_at == ctx.now` fails for a reason nobody will guess. A planning-agent edit;
      filed so it doesn't rely on memory. (Raised in [s-faab97-a], 2026-10-02.)

- [ ] [h-db912b] Leg d of [s-faab97] needs a Watch on strict models fed from YAML. The
      contract's `ContractModel` is strict, and `yaml.safe_load` output validates in Python
      mode: a list does not become a `tuple` (the region `bbox`), and a string does not
      become a `StrEnum` member. If the config models inherit `ContractModel`, type those
      fields `list[...]` or `Literal[...]`, or load through a JSON round trip; if they don't,
      say why in leg d's decisions. A planning-agent edit. (Raised in [s-faab97-a],
      2026-10-02.)

- [ ] [h-55b5f7] stack: pydantic — on a strict model, a model-level `mode="wrap"` or
      `mode="before"` validator makes `model_validate_json` validate its input as Python
      objects, even when the validator passes the input through untouched. JSON strings
      for `date`, `datetime` and enums, and arrays for tuples, then fail with type errors.
      Seen on Pydantic 2.13.5. A field-level `BeforeValidator` on a `str` field is
      harmless, since a string is the same in both modes. To accept and check an input key
      that a computed field also outputs, declare an input-only field with
      `alias="<name>", exclude=True` and compare in an `after` validator, using
      `model_fields_set` to tell an explicit null from an omitted key.

- [ ] [h-ba9546] stack: uv — when `.python-version` names the same minor version as a
      system Python (Homebrew's, say), uv's default `python-preference = "managed"` uses
      the system interpreter if no managed one is installed yet, and the first `uv add`
      builds `.venv` on it. Set `[tool.uv] python-preference = "only-managed"` in
      pyproject before the first `uv add` or `uv sync`; uv then downloads a managed build.
      Taken from uv's documented preference order, not reproduced. Seen with uv 0.11.8.
      When it's written up, extend stack-notes uv.md's "Pin the interpreter before the
      first sync" note rather than adding a new one: pinning isn't enough when the system
      Python has the same minor version.

- [ ] [h-8f03ef] The parcel source port's two behavior tables (nothing found, outside
      coverage, `SourceUnavailable`, `truncated`) have no tests: [s-faab97-a] tests the
      port's types and signatures only, since nothing implements it yet. They belong
      with the first adapter, likely [s-8df673]; whoever plans that sprint checks whether
      its done-when list covers them and moves this item there if it doesn't. (Raised in
      [s-faab97-a], 2026-10-02.)
- [ ] [h-2c3eb1] Lint and format with Ruff. Add `ruff` as a dev dependency and set `[tool.ruff.lint] extend-select = ["I", "UP", "B", "DTZ"]` in `pyproject.toml`, keeping the formatter's defaults. `DTZ` flags naive datetimes such as a bare `datetime.now()`, which the spec forbids (UTC, ending in `Z`). Run `ruff format` once over the tree and commit that alone, then list its hash in `.git-blame-ignore-revs`, so the reformat never shares a diff with a real change. Done when `uv run ruff check` and `uv run ruff format --check` are clean. It waits because leg a is in progress and a reformat would land inside its commits. It lands as the next leg's first commit.
      (Found during [s-faab97-a], 2026-10-03.)
- [ ] [h-f7478e] Type-check with pyright. Add `pyright` as a dev dependency and run it in its default `standard` mode. `strict` waits, because NumPy and shapely make it noisy. Pyright catches what the leg a review found by hand in D11, a NumPy float passed where a `float` is declared, and it checks Pydantic models with no plugin. It is the engine inside VS Code's Pylance, so the editor and the command line agree. The PyPI package runs pyright's npm build and fetches Node on first run if none is installed. Expect a backlog on leg a's code the first time. Fix each error, or silence it on its line with the rule name and a reason (`# pyright: ignore[reportArgumentType]  # why`), never with a bare `# type: ignore`. Done when `uv run pyright` reports 0 errors. Lands with [h-2c3eb1] in the next leg. Revisit Astral's ty when it reaches 1.0; in beta, its diagnostics can change between any two versions.
      (Found during [s-faab97-a], 2026-10-03.)
- [ ] [h-a211a0] Make the checks standing. Add one line at the top of the Done-when list in `docs/sprints/sprint-template.md`: "`uv run pytest`, `uv run ruff check`, `uv run ruff format --check` and `uv run pyright` are clean." Add the same line to each leg of [s-faab97] that is still planned. The other remaining sprints are planned in brief, so they pick it up from the template when they're planned in full. It waits on [h-2c3eb1] and [h-f7478e], because a check can't be a done-when until it passes. It lands in the same leg, after them.
      (Found during [s-faab97-a], 2026-10-03.)
- [ ] [h-7da3ca] kit: standing checks, and an optional Python checks ADR. (1) plan.md
 gains a STANDING CHECKS line beside LLM MODEL, listing the commands every leg must
 leave clean, and the sprint template's Done-when opens with "the standing checks in
 plan.md are clean". Project-agnostic: the line names whatever the stack uses. (2)
 Once one-big-map has landed [h-2c3eb1], [h-f7478e] and [h-a211a0], extract an
 optional ADR from the version that passed: Ruff (with extend-select, a formatter-only
 commit, and .git-blame-ignore-revs), pyright in standard mode, and ignores that name
 the rule and give a reason. init adds it with --with python-checks. Tool facts
 versions, the ty 1.0 Recheck, pyright fetching Node) go in stack-notes, not the ADR.
 (Raised during [s-faab97-a], 2026-10-03.)

- [ ] [h-bdd426] stack: python — `StrEnum` members compare as their string values, so
      `sorted()`, `min()`, `max()` and `<` order them alphabetically and ignore definition
      order. Iterate the enum for definition order, and rank with an explicit tuple.
      Verified on Python 3.14.4.

- [ ] [h-bcfabc] stack: numpy — NumPy 2's scalar `repr` is `np.float64(0.15)`, not
      `0.15`, so `Decimal(repr(x))` raises `InvalidOperation`; convert with `float(x)`
      first. `np.float32` and `np.int64` are not `float` or `int` subclasses, so
      `isinstance` checks reject them. Verified on NumPy 2.5.3.

- [ ] [h-d751de] stack: regex — `\d` matches any Unicode decimal digit (Arabic-Indic `٣`,
      for one) in both Python's `re` and Rust's `regex`, which Pydantic uses for
      `pattern`. Write `[0-9]` when you mean ASCII digits. Verified on Python 3.14.4 and
      Pydantic 2.13.5.

- [ ] [h-ebcbbc] stack: python — in Python's `re`, `$` also matches just before a trailing
      newline, so `re.match(r"^a$", "a\n")` succeeds. Use `re.fullmatch` or `\Z`.
      Pydantic's default Rust engine doesn't do this, so the same pattern behaves
      differently in the two. Verified on Python 3.14.4 and Pydantic 2.13.5.

- [ ] [h-c8bf3e] stack: python — `decimal.ROUND_HALF_UP` rounds half away from zero
      (`-2.5` → `-3`), despite the name. Rounding toward +∞ is `ROUND_CEILING`
      (`-2.5` → `-2`). Verified on Python 3.14.4.

- [ ] [h-c84776] stack: python — `str(timedelta(hours=-7))` prints `-1 day, 17:00:00`.
      Format a UTC offset from the datetime with `f"{dt:%:z}"` (Python 3.12+), which
      prints `-07:00`. Verified on Python 3.14.4.

- [ ] [h-d258ee] stack: pydantic — a strict `float` field silently converts `np.float32`
      (`5.04` becomes `5.039999961853027`). A `dict[str, Any]` field accepts NumPy
      scalars and fails later, at `model_dump_json`, with `PydanticSerializationError`.
      `dict[str, JsonValue]` rejects them when the model is built. Verified on Pydantic
      2.13.5 with NumPy 2.5.3.
