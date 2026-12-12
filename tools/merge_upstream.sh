#!/usr/bin/env bash
# Merge upstream/main into the current branch, keeping the gallery removed.
#
# Paths this fork deleted on purpose stay deleted: a conflict where upstream
# changed one of them ("deleted by us") is resolved by deleting it again, and
# files upstream adds under them are dropped. Any other conflict is listed in
# conflicts.txt (exit 1) and left for you to resolve; with --abort the merge is
# aborted instead (used by the sync workflow).
#
# Usage:  git fetch upstream && tools/merge_upstream.sh [--abort] [upstream-ref]
set -euo pipefail

abort=false
if [[ "${1:-}" == "--abort" ]]; then abort=true; shift; fi
ref="${1:-upstream/main}"
removed=(site .github/workflows/site.yml skills/stack-diagram/scripts/share.py)

is_removed() {
  local f="$1" p
  for p in "${removed[@]}"; do
    [[ "$f" == "$p" || "$f" == "$p/"* ]] && return 0
  done
  return 1
}

rm -f conflicts.txt auto-resolved.txt
git merge --no-commit --no-ff "$ref" >/dev/null 2>&1 || true
if ! git rev-parse -q --verify MERGE_HEAD >/dev/null; then
  echo "Nothing to merge from $ref"
  exit 0
fi

# Unmerged paths: "DU" = deleted by us, modified by them.
while IFS= read -r line; do
  st="${line:0:2}"; f="${line:3}"
  if [[ "$st" == "DU" ]] && is_removed "$f"; then
    git rm -q --cached -- "$f"
    rm -f -- "$f"
    echo "$f" >> auto-resolved.txt
  else
    echo "$f" >> conflicts.txt
  fi
done < <(git status --porcelain=v1 --untracked-files=no | grep -E '^(DD|AU|UD|UA|DU|AA|UU) ')

# Files upstream added under the removed paths merge cleanly; drop them too.
for p in "${removed[@]}"; do
  if git ls-files --error-unmatch -- "$p" >/dev/null 2>&1; then
    git ls-files -- "$p" >> auto-resolved.txt
    git rm -rqf -- "$p"
  fi
  # Leftover (now empty) folders would still trip check_no_share.py.
  if [[ -e "$p" ]] && [[ -z "$(git ls-files -- "$p")" ]]; then rm -rf -- "$p"; fi
done

if [[ -s conflicts.txt ]]; then
  echo "Conflicts that need a manual merge:"
  sed 's/^/  /' conflicts.txt
  if $abort; then
    git merge --abort
  else
    echo "Gallery files are already kept deleted. Resolve the files above, then:"
    echo "  python tools/check_no_share.py && git commit"
  fi
  exit 1
fi

git commit -q --no-edit
if [[ -s auto-resolved.txt ]]; then
  sort -u -o auto-resolved.txt auto-resolved.txt
  echo "Kept deleted ($(wc -l < auto-resolved.txt) file(s) upstream changed or added)"
fi
echo "Merged $ref"
