#!/usr/bin/env bash
# clean-clone.sh: prove that a fresh copy of this repo installs and passes its tests.
#
# WHAT THIS CHECKS
#   Your working folder holds things a fresh clone won't have: uncommitted
#   edits, untracked files, and everything .gitignore hides (.venv, .env,
#   caches). Tests can pass here only because of one of those. A clean clone
#   holds only what's committed. If it syncs and goes green, anyone else
#   (or CI) gets the same result from the repo alone.
#
# WHY IT'S SAFE
#   - `git clone` from a local folder only READS your repo. It never writes to it.
#   - Everything new goes into a throwaway folder under /tmp, never in your repo.
#   - `uv sync` builds its .venv inside that throwaway folder. Your repo's
#     .venv is never touched.
#   - uv keeps a shared download cache in your home folder. That's only a
#     speed-up. Nothing in it changes your repo.
#   - The script runs in its own process, so its `cd` doesn't move your terminal.
#   - The throwaway folder is deleted at the end. If something fails, it's
#     kept so you can look, and the script tells you where it is.
#
# USAGE
#   scripts/clean-clone.sh      # from anywhere inside the repo

# Stop at the first failing command (-e), treat an unset variable as an
# error (-u), and fail a pipe if any part of it fails (pipefail).
set -euo pipefail

# Find the repo's top folder, so the script works from any subfolder.
root="$(git rev-parse --show-toplevel)"

# A clone copies commits, not your working folder. Warn if anything is
# uncommitted, because that part won't be tested.
if [ -n "$(git -C "$root" status --porcelain)" ]; then
  echo "Note: these changes are NOT committed, so the clone won't have them:"
  git -C "$root" status --short
  echo
fi

echo "Testing the last commit on your current branch:"
git -C "$root" log -1 --format='  %s'
echo

# Make a new, uniquely named, empty folder under /tmp. mktemp guarantees it
# didn't exist before, so nothing of yours can be inside it.
tmp="$(mktemp -d /tmp/clean-clone.XXXXXX)"

# On exit, pass or fail, decide what happens to the throwaway folder.
# The guard means rm -rf only ever runs on a folder this script just made.
cleanup() {
  status=$?
  case "$tmp" in
    /tmp/clean-clone.*) ;;
    *) echo "Refusing to delete unexpected path: $tmp"; exit 1 ;;
  esac
  if [ "$status" -eq 0 ]; then
    rm -rf "$tmp"
  else
    echo
    echo "FAILED. The clone is kept at $tmp so you can look around."
    echo "Delete it when you're done:  rm -rf $tmp"
  fi
}
trap cleanup EXIT

# 1. Clone. A local clone checks out whatever branch your repo is on.
echo "== git clone (into $tmp/repo)"
git clone --quiet "$root" "$tmp/repo"
cd "$tmp/repo"

# 2. Install. --locked makes uv stop with an error if uv.lock doesn't match
#    pyproject.toml, instead of quietly rewriting it. A stale lock fails here.
echo "== uv sync --locked"
uv sync --locked

# 3. Confirm the new .venv sits on a uv-managed Python, not Homebrew's
#    (ADR-003). sys.base_prefix is the install the venv was built from.
#    uv-managed installs live under .../uv/python/.
base="$(uv run --locked python -c 'import sys; print(sys.base_prefix)')"
echo "== Python: $base"
case "$base" in
  */uv/python/*) ;;
  *) echo "Not a uv-managed Python. Check python-preference in pyproject.toml."; exit 1 ;;
esac

# 4. Test.
echo "== uv run --locked pytest"
uv run --locked pytest

echo
echo "PASSED: a clean clone syncs and goes green."