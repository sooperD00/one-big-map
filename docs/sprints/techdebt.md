# Tech Debt

Deferred work, probably for a while. Anything that turns out to be needed soon belongs in a sprint
or in Housekeeping, not here.

IDs are identity, not order: nothing here is renumbered, and the count is what matters.

- [ ] [t-4db246] The User-Agent contact is a personal address. It lives outside the repo in `OBM_CONTACT` (see the spec's App config format), so nothing needs scrubbing, but every public service the build queries sees it. Worth doing once a Gargoyle Labs domain exists: set `OBM_CONTACT` to a project address there.
      (Found in Phase 0 planning, 2026-10-01.)
- [ ] [t-7cab9c] kit: package the kit and the stack notes as one Claude Code plugin. Slash
      commands /sprint-new, /leg-handoff and /sprint-close, the stack notes available to
      every session without --add-dir, and the private-words check and a future linter as
      hooks. One install per machine in place of two clones, an alias and per-repo setup.
      Wait until both have settled: a second project has run on the kit, a review has
      promoted its kit: and stack: items, and the note format has stopped changing.
      Packaging before then freezes the shape of one project. (Raised while setting up
      stack-notes, 2026-10-02.)
- [ ] [t-dd2089] Guard the public repos against private words: a shared pre-commit hook, a CI
      check, and the agent rule. The plan, with checklists, is private-words-guard.md in
      ~/repos/privacy. Until it lands, nothing but care keeps a private name (a client, this
      project, a host) out of stack-notes, sprinter-kit and application-pipeline, and agents
      commit to them from more than one place. Decide D3 first: whether agents may push to
      a public repo at all. (Raised while setting up stack-notes, 2026-10-02.)