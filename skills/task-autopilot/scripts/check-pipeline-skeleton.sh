#!/usr/bin/env bash
# Compare the `## P<n>` stage headings of the lxp_services core pipeline and this skill's
# generic fallback. Usage: check-pipeline-skeleton.sh <lxp PIPELINE.md> [fallback PIPELINE.md]
# Exit 0 = same headings, 1 = they differ (the diff is printed), 2 = usage or read error.
set -euo pipefail

[ $# -ge 1 ] || { echo "usage: $0 <lxp PIPELINE.md> [fallback PIPELINE.md]" >&2; exit 2; }
lxp=$1
fallback=${2:-"$(cd "$(dirname "$0")/.." && pwd)/PIPELINE.md"}

# An unreadable file or one with no stage headings is an input error, not a match.
a=$(grep -E '^## P[0-9]' "$lxp") || { echo "no stage headings read from $lxp" >&2; exit 2; }
b=$(grep -E '^## P[0-9]' "$fallback") || { echo "no stage headings read from $fallback" >&2; exit 2; }
if [ "$a" = "$b" ]; then
  echo "OK: stage headings match"
else
  diff <(printf '%s\n' "$a") <(printf '%s\n' "$b") || true
  echo "FAIL: stage headings differ between $lxp and $fallback" >&2
  exit 1
fi
