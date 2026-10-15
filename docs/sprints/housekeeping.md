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
- [ ] [h-7617ad] kit: Decide at kit review whether ADR-NNN's review files (r-/a- pairs, C/F/D IDs, docs/sprints/reviews/) belong in sprinter-kit as a standard ADR. (Raised while closing the contract review, 2026-10-05.)
- [ ] [h-317d79] kit: Capture how ADR files should be named: Name the topic, not the verdict. For example, if a later ADR moves the files somewhere else, `review-files` still describes it. `tracked-review-files` would then be wrong.
- [ ] [h-f44ef7] kit: Ship template docs/ESSAY.md and docs/field-guide.md with setup, each opening with one line on what goes in it. ESSAY.md: the argument this project makes (what people assume about the problem, what's true instead, and how the design follows). field-guide.md: domain terms, how they relate, and where they bite. (Raised 2026-10-05.)
- [ ] [h-6c1d2c] kit: define and document an agent reflection process, with its own prompt
      and output template. Today's case: a coding agent wrote weak tests, reflected on
      them, and proposed text for a test-writing ADR. The loop works, but it runs ad hoc,
      and its output lands wherever the chat happens to end. (Raised during leg review,
      2026-10-05.)
      - [ ] Decide the read scope first. A reflect pass needs your execution record
            (DEVLOG, completed legs), and no agent reads those today. Write the exception
            down, with the reason. Hand reflect its inputs through a reading list, so the
            read guard stays as written.
      - [ ] Name the two triggers: in-leg (a review finding the agent should explain) and
            batch (the later reflect agent, run across r-/a- review pairs at kit review).
      - [ ] Write the template. Each finding gets one entry: what happened, evidence (file
            + leg id), why it happened, proposed change, destination, and a verdict slot
            that only you fill (accept / reject / defer).
      - [ ] Fix the destination list: ADR, prompt, hook, script, stack-notes, field guide,
            kit. A finding with no destination goes to learnings, not the process.
      - [ ] Write the prompt. It proposes and never edits. You route the accepted entries,
            and ADR text goes through the planning agent.
      - [ ] Add a "Reflection" section to the kit handbook. The template ships in the kit;
            the prompt lives with your private prompts.
- [ ] [h-4cdf4e] kit: define a new `Kind`: models / contracts. See DEVLOG/sizing-appetite-modeling-and-design-gating-20261005.txt.
- [ ] [h-e48493] move docs/reading into docs/sprints/reading because they all match up with sprints; find references to that location across the .md and .txt files in one-big-map repo and fix the pointers and links.
- [ ] [h-3a999a] kit: move docs/reading into docs/sprints/reading because they all match up with sprints; find references to that location across the .md and .txt files in one-big-map repo and fix the pointers and links.
- [ ] [h-b5016f] stack: pydantic — `model_copy(update=...)` skips validation, so no validator runs on the copy and a cross-field rule can be broken with no error. On a frozen model it is the obvious way to change one field, which makes it easy to reach for. Build the changed record with `Model.model_validate({**m.model_dump(), ...})` instead. The copy is also shallow: its lists and dicts are the original's own objects. Verified on Pydantic 2.13.5. The docs say "the data is not validated before creating the new model."
      (Found in the answer.py review, 2026-10-06.)
- [ ] [h-62d0cb] stack: pydantic — a strict `float` field accepts anything with `__float__`, not only `float` and `int`. `Decimal("2.5")` and `Fraction(1, 4)` convert, `np.int64(640)` becomes `640.0` and `np.bool_(True)` becomes `1.0`, all without complaint, and in an `int | float` union a NumPy integer lands as a float. Only `bool` and `str` are refused. This extends the note "NumPy scalars slip into models". Verified on Pydantic 2.13.5 and NumPy 2.5.3. The docs' conversion table lists only `float` and `int`.
      (Found in the answer.py review, 2026-10-06.)
- [ ] [h-648b9a] stack: pytest — `pytest.raises(ValidationError, match="value")` passes for every Pydantic error. `match` is `re.search` over the error's text, and that text always holds `input_value=` and a clipped repr of the input, so a short common word matches by accident. Assert on `exc.errors()[i]["loc"]` or `["type"]`, or match a phrase only your own message contains. Verified on pytest 9.1.1 and Pydantic 2.13.5.
      (Found in the answer.py review, 2026-10-06.)
- [ ] [h-26a1ca] kit: seven fixes to the review prompt, found while running it on a two-file review.
      (Raised in the answer.py review, 2026-10-06.)
      - [ ] The memory guards name tools one harness has and another doesn't (`memory_read`, `conversation_search`, `recent_chats`). Say what to do when they are absent, and name the project docs that carry intent, so the intent pass has something to read.
      - [ ] [t-b6ac9f] says "record who found each finding" was added to the prompt. It isn't there. Add a Found by column to the COMPARE table: human, review agent, spec or tool.
      - [ ] Say whether EXPECT is written before or after reading the file under review. Before is the blinder check.
      - [ ] Replace step 2's open question with the table that was agreed: E#, Status, Evidence, Found by, Lands in.
      - [ ] "One commit" doesn't fit a file with several commits behind it. Say: review the files as they stand, and list the commits.
      - [ ] The template numbers nothing. Say that D, C and F numbers continue the leg's series, so a sprint file's "(D5)" stays unique, and name a letter for paste-ready doc edits.
      - [ ] "Docs before code" and a test that reads the spec's tables make a red window between the docs turn and the code turn. Say it is expected, and have the checklist name the tests that go red and the turn that turns them green.
- [ ] [h-990aaf] kit: add `[c]` to ADR-001's Checklist marks. Review files use it, and ADR-001 defines only `[x]`, `[ ]`, `[-]` and `[~]`.
      (Raised in the answer.py review, 2026-10-07.)
      - [ ] Define `[c]` as captured: the item was conceived here, then captured in the place it should be done or tracked (a sprint, `housekeeping.md`, `techdebt.md`).
      - [ ] Say that `[-]` is different. It means "skipped here and deferred: it reopens as `[ ]` in the place named". That is work this list owned and gave up, and it needs its "deferred to, and why" sentence.
      - [ ] Once ADR-001 carries it, delete the `## Vocabulary` sections from the templates and READMEs in sprinter-kit.
      - [ ] Those sections also define `[r]`, `[!]` and RNU. Give them a home in ADR-001 in the same change, or they lose their only definition when the sections go.
- [ ] [h-2f1b08] stack: pydantic — on a model with `extra="forbid"`, JSON input accepts a key equal to an aliased field's Python name, and drops its value. Given `b_given: int | None = Field(default=None, alias="b")`, `model_validate_json('{"a": 1, "b_given": 5}')` returns `b_given=None` with no error, whatever the value holds. `model_validate` and `model_validate_strings` reject the same key as `extra_forbidden`. With a required aliased field, the only error is the alias reported missing. With `validate_by_name=True` the name is a real input, and when both spellings are present the alias wins and the other value is dropped. So a closed model is not closed to those key names in JSON mode. Don't count on `extra="forbid"` to catch them, and test an input-only alias field with JSON text as well as Python input. Verified on Pydantic 2.13.5 and pydantic-core 2.46.5. The alias docs don't describe it.
      (Found in the dossier.py review, 2026-10-08.)
- [ ] [h-8ac654] stack: pydantic — the note "A model-level `before` or `wrap` validator turns strict JSON input into Python input" says to compare an input-only field in an `after` validator, with `model_fields_set`. That leaves what the input said stored on the model, so a model loaded with the key is not `==` to the same model loaded without it, though both dump the same JSON. Give the input-only field a `field_validator` instead: compare the input with the value derived from `info.data`, and return None. Nothing is stored, `==` holds after a round trip, the error lands on the key that is wrong, and `model_fields_set` isn't needed, because a field validator doesn't run for an omitted key. Two cautions. `info.data` holds only the fields declared above this one, so declare the source field first and keep a test that fails when the order changes. And a source field that failed validation is missing from `info.data`, so skip the check there. Verified on Pydantic 2.13.5.
      (Found in the dossier.py review, 2026-10-08.)
- [ ] [h-5a79e2] kit: five fixes to the review templates, found while running the review prompt on four files.
      (Raised in the dossier.py review, 2026-10-08.)
      - [ ] `e-template.md`: the sample row has one more cell than its header. It ends `| pending | | | ||`.
      - [ ] `e-template.md`: add the three headings its own text and the earlier `e-` files use: Found in the code (N#), Intent pass, and Process notes (K#).
      - [x] Pick one home for Exercises. The `r-` template has the section, and the prompt and the `l-` template put them in the teaching file. That file is outside git, so a tracked `r-` file can't point at it. Done in the kit on 2026-10-08: the section moved from the `r-` template to the `l-` template.
      - [ ] Give "Lands in" a value for a closed row that is worth teaching, or say that `—` is right and the `l-` file carries it.
      - [ ] The template wants `F#`, `C#` and `P#` in "Lands in" at COMPARE, and the prompt compiles the Agent Checklist at step 5. Say that IDs for items waiting on no decision are reserved at step 3.
- [ ] [h-c0acc2] kit: write down how a module docstring is written, as an ADR or a handbook section. The model is `fields.py` in one-big-map's contract package: what the file builds and why, in the order a reader meets it, with one comparison to something the reader already knows, such as SQL or a spreadsheet. A docstring says what the file does, never what the language does. A one-line docstring that only names the object orients nobody. Draft is at `~/repos/sprinter-kit/docs/sprints/drafts/s-b45e6c-adr-NNN-docstrings.md`, with code prompt bullet and reference to ADR draft in sprinter-kit commit 363d1d9.
      (Raised in the dossier.py review, 2026-10-08.)
- [ ] [h-9e927b] kit: say in one place where a review turn's record goes: in the `r-` file, as a tick and a `result:` line. Three sources gave the coding agent three answers.
      (Raised in the dossier.py review, 2026-10-08.)
      - [ ] The coding prompt's REVIEW TURNS section says to answer in the `r-` file. Say what an answer is: tick each box as its turn ends, and put a `result:` line under an item that has an `expect` or a `run`.
      - [ ] The checklist's closing item says "Tick each item in this checklist", as if every box waits for the last turn. In the `r-` template, make it: confirm every box is ticked.
      - [ ] Say that `a-` files are retired. `docs/sprints/reviews/` holds four, and git shows the answer.py review writing to one in every turn, so a new agent finds the old workflow and may copy it.
- [ ] [h-3e44b4] kit: a review turn has no reading list of its own, so the coding agent works the review checklist under the leg's list, which was written for the first coding session.
      (Raised in the dossier.py review, 2026-10-08.)
      - [ ] The leg's list forbids files a checklist edits. Leg a's puts `design.md`, `plan.md` and the other sprint files under DO NOT READ and says not to edit the spec, and TURN 1 of the dossier.py checklist edits all four. Say in the coding prompt's guards that a file a checklist item names is open at the place it names, without asking first, and that a decided spec edit overrides the list.
      - [ ] The list's line numbers go stale. Leg a's were written at `53b0f8b`, and the spec's Dossier section has since moved from line 715 to line 737. Say to read a listed section by its heading when the numbers no longer fit.
- [ ] [h-2f6867] stack: pydantic — a `NamedTuple` field isn't held to strict mode for its container. On a strict model, Python input may give it a list, a plain tuple or a dict of its field names, and JSON input may give it an array or an object. Each becomes the NamedTuple with no error, while a plain `tuple[...]` field beside it rejects a list in Python mode (`tuple_type`). The items inside stay strict: a number for a `str` item is rejected, and so is an extra item. The JSON Schema says array only. So a record with such a field accepts an object its schema doesn't describe, and a rule of thumb like "strict Python input rejects the arrays JSON uses for tuples" is false for it. To refuse the object form, add a field-level `BeforeValidator` that raises on a dict. That works because the NamedTuple still takes a list afterwards. Verified on Pydantic 2.13.5. The docs' conversion table didn't render when checked, so no source yet.
      (Found in the dossier.py review, 2026-10-08.)
 - [ ] [h-a273c7] kit: the close-the-leg grep finds the reading list that tells you to run it.
 `reading-list-template.txt:101` (`git grep 'SPRINT-<id>-<leg>'`), `sprint-template.md:52` and
 ADR-001:151 (`git grep 'SPRINT-<id>'`) all match the leg's own reading list, which quotes the
 command. Add `-- ':!docs/reading'` to all three, in sprinter-kit and here.
      (Found during the [s-faab97-a] parcel port review, 2026-10-15.)
- [ ] [h-f0c302] kit: add `git cite` = `git config --global alias.cite '!r=$(basename "$(git rev-parse --show-toplevel)"); git log -5 --format="($r %h)  %s"'` to sprinter-kit. nice to cite back to K#
items in the e-files when I'm editing, and for other reasons, but gotta run it (it's machine-wide,
ask Claude if it belongs in sprinter-kit or not. I think so. Easy to put in a script.)
- [ ] [h-f338d2] kit: Nothing defines the `a.6` in the commit subject `review(faab97-a.6)`. It was read
  off the previous review's subjects and the sprint's commit table. (e-faab97-a-foundation-parcel-port.md: K4)
- [ ] [h-d00f66] kit: write the actual grep command an actor should run at close of leg. Several files have been converted to .md by convention, so either exclude .md or figure something else out. This is in housekeeping because it really needs to be tested on existing code-bases (more than one) to see if the command and workflow really works. Likely some thought about design needs to be done for this one.
