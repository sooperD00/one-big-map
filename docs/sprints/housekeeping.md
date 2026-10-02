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
