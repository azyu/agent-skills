#!/usr/bin/env bash
# Gemini neon third-party review for github-autopilot (SKILL.md section 6, step 2). task-autopilot
# dropped its neon step on 2026-12-07; the script stays here because github-autopilot calls this path.
# Stage only the files in scope and inspect the index before sending a diff.
#
#   bash ~/.claude/skills/task-autopilot/scripts/neon-review.sh <slug> <round> [base]
#
# Writes $TMPDIR/task-<slug>-neon-r<round>.json and prints the review text.
# Exit 0: the run completed (the caller still reads the limitation statement).
# Exit 1: incomplete run or occupied result path. Exit 2: diff too large -> Hold.
set -uo pipefail

slug="${1:?slug required}"
round="${2:?round required}"
base="${3:-origin/main}"
prompt="${TMPDIR:-/tmp}/task-${slug}-neon-prompt-r${round}.md"
out="${TMPDIR:-/tmp}/task-${slug}-neon-r${round}.json"
# ARG_MAX is 1048576 on macOS (getconf, 2026-12-02); the prompt is one argv entry and shares it with env.
max_bytes=800000

if [ -e "$out" ]; then
  echo "occupied: $out — use the next round number" >&2
  exit 1
fi

# Without this line neon calls Bash, headless mode denies it, and agy exits 0 with an empty response.
instruction='Do not call any tools. The full diff is below; answer from it alone. review-only; do not modify files. Review for correctness bugs, regressions, and broken repository rules. Code outside the diff is not visible to you; say so when a finding depends on it. First line: BLOCKING or NONE. Then one finding per item with file:line and the reason.'

merge_base=$(git merge-base "$base" HEAD) || exit 1
if git diff --cached --quiet "$merge_base"; then
  echo "nothing staged against $base — stage the intended paths first" >&2
  exit 1
fi

build() {
  { printf '%s\n```diff\n' "$instruction"; git diff --cached "$@" "$merge_base"; printf '```\n'; } > "$prompt"
}

# -W adds the enclosing function to each hunk; drop it when that alone overflows the limit.
build -W
if [ "$(wc -c < "$prompt")" -gt "$max_bytes" ]; then
  build
fi
size=$(wc -c < "$prompt")
if [ "$size" -gt "$max_bytes" ]; then
  echo "too large: $size bytes > $max_bytes — Hold, do not split the diff" >&2
  exit 2
fi

agy -p "$(cat "$prompt")" --model gemini-4-neon-high --mode plan --print-timeout 600s \
  --output-format json </dev/null > "$out"
code=$?
if [ "$code" -ne 0 ]; then
  echo "agy exited $code" >&2
  exit 1
fi

if ! jq -e '.status == "SUCCESS" and ((.denied_actions // []) | length == 0) and ((.response // "") | length > 0)' "$out" > /dev/null; then
  echo "incomplete: $(jq -c '{status, denied_actions, response_len: ((.response // "") | length)}' "$out")" >&2
  exit 1
fi

jq -r .response "$out"
