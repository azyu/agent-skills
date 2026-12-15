#!/usr/bin/env bash
# Run the anti-slop skill in a headless Claude Code session and judge whether it completed.
# Usage: run-headless.sh <base> <head> <requirements-file> <out-json>
# Run from the repository. Exit: 0 reviewed or no diff, 1 incomplete, 3 something wrote during the
# read-only review (inspect before continuing; the caller's checkout is left as it was found).
#
# Why each guard exists (measured 2026-12-07, Claude Code 2.1.337):
# - The skill's allowed-tools only add permissions. The user's settings still allow Bash(git:*),
#   Bash(rm:*), Bash(python3:*) and more, so a permission mode alone does not make the run
#   read-only. `--setting-sources project` would drop those, but it also drops user-scope skills,
#   anti-slop included. So the review runs in a throwaway detached worktree at <head>: whatever it
#   writes lands there, and Read/rg see exactly the committed snapshot, not uncommitted work.
#   Writes to git state shared across worktrees (refs, config) are caught by a before/after
#   comparison, which cannot tell who wrote: any move of a non-remote ref (a commit, a new branch
#   or tag, a stash) exits 3, whichever session made it. Two kinds of ref are left out because
#   concurrent sessions move them and the review cannot: remote-tracking refs (a `git fetch`; the
#   review cannot fetch, denied below) and branches checked out in another worktree, before or
#   after the review (a sibling session's commit, measured 2026-12-15 as a false exit 3; git
#   refuses `branch -f` on them and `git commit` is denied). Left undetected as a result: a review
#   that runs `git -C <sibling worktree> commit`, which the `Bash(git commit:*)` deny does not match.
# - Without --strict-mcp-config the child loads every MCP server and claude.ai connector, Slack
#   send and Jira write tools included; with it, Task/Bash/Read remain and the skill still loads.
# - The child loads the user's CLAUDE.md, so its result can open with a greeting or summary before
#   the report: the header check matches at any line start, not only at the beginning.
# - `permission_denials` stayed empty while Bash calls were denied, and a subagent's tool results
#   never reach the JSON output, so the denial count covers the parent session only.
set -uo pipefail

if [[ $# -ne 4 ]]; then
  echo "usage: run-headless.sh <base> <head> <requirements-file> <out-json>" >&2
  exit 1
fi
req=$3 out=$4
limit=${ANTI_SLOP_TIMEOUT_SEC:-1200}

[[ -e "$out" ]] && { echo "anti-slop: output path already exists: $out" >&2; exit 1; }
[[ -s "$req" ]] || { echo "anti-slop: requirements file missing or empty: $req" >&2; exit 1; }
base=$(git rev-parse --verify --quiet "$1^{commit}") || { echo "anti-slop: unknown base: $1" >&2; exit 1; }
head=$(git rev-parse --verify --quiet "$2^{commit}") || { echo "anti-slop: unknown head: $2" >&2; exit 1; }
mb=$(git merge-base "$base" "$head") || { echo "anti-slop: no merge-base for $1 and $2" >&2; exit 1; }
if git diff --quiet "$mb" "$head"; then
  echo "anti-slop: no diff between $mb and $head"
  exit 0
fi

common=$(git rev-parse --path-format=absolute --git-common-dir)
refs() { git for-each-ref --format='%(objectname) %(refname)' | grep -v ' refs/remotes/'; }
# Branches checked out in other worktrees belong to concurrent sessions. The review cannot move
# them: `git commit` and `git update-ref` are denied and git refuses `branch -f` on them.
others() {
  git worktree list --porcelain | awk -v self="$(git rev-parse --show-toplevel)" \
    '/^worktree /{wt=substr($0,10)} /^branch /{if (wt != self) print substr($0,8)}'
}
drop_others() { awk 'NR==FNR{x[$0]; next} !($2 in x)' <(printf '%s\n' "$excluded") -; }
# One labelled line per part, so a mismatch can say which part changed.
snapshot() {
  printf '%s\n' "checkout HEAD: $(git rev-parse HEAD)" \
    "checkout diff: $(git diff HEAD --binary | shasum)" \
    "checkout untracked files: $(git ls-files --others --exclude-standard | shasum)" \
    "config: $(shasum <"$common/config")"
}
before=$(snapshot)
refs_before=$(refs)
others_before=$(others)

wt=$(mktemp -d "${TMPDIR:-/tmp}/anti-slop-wt.XXXXXX")
git worktree add --quiet --detach "$wt" "$head" || { echo "anti-slop: could not create worktree" >&2; exit 1; }
cleanup() { git worktree remove --force "$wt" 2>/dev/null; rm -rf "$wt"; git worktree prune; }
trap cleanup EXIT

(cd "$wt" && exec claude -p "/anti-slop $base $head -- $req" \
  --permission-mode dontAsk \
  --strict-mcp-config \
  --tools "Bash,Read,Agent" \
  --disallowedTools "Bash(rm:*)" "Bash(mv:*)" "Bash(cp:*)" "Bash(python3:*)" "Bash(node:*)" \
  "Bash(npx:*)" "Bash(pnpm:*)" "Bash(git commit:*)" "Bash(git push:*)" "Bash(git reset:*)" \
  "Bash(git checkout:*)" "Bash(git switch:*)" "Bash(git restore:*)" "Bash(git clean:*)" \
  "Bash(git stash:*)" "Bash(git add:*)" "Bash(git rebase:*)" "Bash(git merge:*)" \
  "Bash(git worktree:*)" "Bash(git fetch:*)" "Bash(git pull:*)" "Bash(git config:*)" \
  "Bash(git update-ref:*)" "Bash(git tag:*)" "Bash(git notes:*)" "Bash(git gc:*)" \
  --output-format json) >"$out" 2>"$out.err" &
pid=$!
# Stop a hung run so the caller can record it as incomplete and move on.
(sleep "$limit" && pkill -P "$pid"; kill "$pid") 2>/dev/null &
watchdog=$!
wait "$pid"
rc=$?
pkill -P "$watchdog" 2>/dev/null
kill "$watchdog" 2>/dev/null
wait "$watchdog" 2>/dev/null

wt_status=$(git -C "$wt" status --porcelain=v1 -uall)
after=$(snapshot)
excluded=$(printf '%s\n' "$others_before" "$(others)" | sort -u)
own_before=$(drop_others <<<"$refs_before")
own_after=$(refs | drop_others)
if [[ -n "$wt_status" || "$after" != "$before" || "$own_after" != "$own_before" ]]; then
  # Name what changed so the Hold record can tell a review write from concurrent work in
  # another worktree. Config is reported as changed or not, never by value.
  echo "anti-slop: the review wrote to the worktree, the checkout, or shared git state" >&2
  [[ -n "$wt_status" ]] && printf 'changed: review worktree\n%s\n' "$wt_status" >&2
  while IFS= read -r line; do
    grep -qxF -- "$line" <<<"$before" || echo "changed: ${line%%:*}" >&2
  done <<<"$after"
  if [[ "$own_after" != "$own_before" ]]; then
    echo "changed: refs" >&2
    diff <(printf '%s\n' "$own_before") <(printf '%s\n' "$own_after") | grep '^[<>]' | sed 's/^</ref before:/; s/^>/ref after: /' >&2
  fi
  exit 3
fi
if [[ $rc -ne 0 ]]; then
  echo "anti-slop: claude exited $rc (143 = stopped after ${limit}s)" >&2
  exit 1
fi
if ! jq -e '.[-1] | .is_error == false and (.result | test("(^|\n)# Anti-Slop Review:")) and (.result | test("\n## 판정: "))' "$out" >/dev/null 2>&1; then
  echo "anti-slop: result is missing the report header or the verdict line" >&2
  exit 1
fi
denials=$(jq '[.[] | select(.type == "user") | .message.content[]? | select(.type == "tool_result")
  | (.content | tostring) | select(test("Permission to use [A-Za-z]+ has been denied"))] | length' "$out")
echo "anti-slop: reviewed; denied tool calls in the parent session: $denials (subagent denials are not visible)"
jq -r '.[-1].result | split("\n") | map(select(startswith("## 판정: "))) | .[0]' "$out"
