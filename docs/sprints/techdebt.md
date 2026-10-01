# Tech Debt

Deferred work, probably for a while. Anything that turns out to be needed soon belongs in a sprint
or in Housekeeping, not here.

IDs are identity, not order: nothing here is renumbered, and the count is what matters.

- [ ] [t-4db246] The User-Agent contact is a personal address. It lives outside the repo in `OBM_CONTACT` (see the spec's App config format), so nothing needs scrubbing, but every public service the build queries sees it. Worth doing once a Gargoyle Labs domain exists: set `OBM_CONTACT` to a project address there.
      (Found in Phase 0 planning, 2026-10-01.)
