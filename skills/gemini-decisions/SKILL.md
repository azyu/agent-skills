---
name: gemini-decisions
description: Use the shared `gdec` CLI to run Gemini Decisions API (`gemini-decision-1`, `v1beta`) evaluations with pre-flight checks, Keychain auth, blind ID permutation, fixed anchors, and ledger auditing.
---

# Gemini Decisions (`gdec`)

Confirm `gdec` is on `PATH` before use. Use `gdec` for closed-set, zero-output-token calibrated probability evaluations (`noul`, `choice`, `score`) over text, JSON, image, PDF, audio, or video inputs.

## Role Boundaries (Enforced by CLI)

- Producers may use `--mode exploratory` for draft self-checks only. Never present those results as verdicts.
- Use `--mode verdict` only for an authorized project QA role or the authorized orchestrator or owner for cross-project comparisons. Check the local caller policy. Use the actual caller identity. Never impersonate another role.
- **No 4th-voter majority pooling**: `gemini-decision-1` is in the Gemini family alongside `neon`. Never fold its output into a 4-way majority vote; present it side-by-side as a repeatable quantitative measurement and falsification signal.

## Standard Workflow (`auth status` → `dry-run` → `run` → `audit`)

Set `CALLER` to the actual authorized caller. Confirm permission to send the inputs and incur API charges before `run`. A dry run does not authorize a live evaluation.

```sh
# 1. Check macOS Keychain & env status (never prints keys)
gdec auth status

# 2. Pre-flight validation (no API call): token cap, <=1000 questions, secret scan, anonymization preview
gdec dry-run --manifest manifest.yaml --mode verdict --caller "$CALLER"

# 3. Execute evaluation (logs to ~/.local/state/gdec/runs.jsonl)
gdec run --manifest manifest.yaml \
  --mode verdict \
  --caller "$CALLER" \
  --permutations 2 \
  --repeat 1 \
  --out report.json

# Direct input+rubric shorthand (exploratory)
gdec run --input draft_a.md draft_b.md --rubric rubric.yaml \
  --mode exploratory --caller "$CALLER"

# 4. Audit recent usage, permutation inconsistency, anchor pass rate, and promotion triggers
gdec audit --since 7d
```

- **Auth setup**: The macOS Keychain is checked first. Use `gdec auth set` (dedicated project key/quota) or `gdec auth migrate-env`. Temporary env fallback requires `--allow-env-fallback`. Never print API keys.

## Rubric YAML Contract

Required top-level fields: `id`, `version`, `frozen` (`true|false`), `domain`, `questions`.

```yaml
id: example-event-check
version: "1.0.0"
frozen: true          # Required true (+ git clean if in a repo) for --mode verdict
domain: example-project
questions:
  prefer_option:
    type: choice
    instructions: "Select which anonymized candidate has clearer player trade-offs."
    criteria:
      cand_a: "Candidate {{cand_a}} is clearer and better balanced."
      cand_b: "Candidate {{cand_b}} is clearer and better balanced."
  has_clear_tradeoff:
    type: noul
    instructions: "Does the candidate state both a clear benefit and a concrete downside?"
    anchor: { role: high, min_prob: 0.70 }
  clarity_score:
    type: score
    instructions: "Rate mechanical clarity from 0 to 3."
    criteria:
      - "0: Ambiguous or incomplete rules"
      - "1: Understandable but missing key numbers"
      - "2: Clear rules with minor ambiguity"
      - "3: Unambiguous, complete, directly playable"
    anchor: { role: high, min_score: 1.5 }
```

## `gemini-decision-1` (`v1beta`) Constraints

- **Model never sees question keys**: Put the full question prompt in `instructions`.
- **`score` scale**: 2–10 linear levels with explicit anchor text per level (0-based index). Include 2–3 fixed high/low anchor questions when calibrating.
- **Alphabetical `choice` key sorting & tie-break**: The API sorts choice keys alphabetically regardless of JSON order. For `mode=verdict`, `gdec` enforces `--permutations >= 2` with randomized opaque IDs whose alphabetical order is inverted between permutations; any top-choice reversal is flagged `indeterminate: true` (do not treat as a winner).
- **Whole-request HTTP 400 failure**: Safety-filter blocks or missing answers fail the entire run with a non-zero exit code—never treat partial output as a pass.
- **Context & billing**: 262,144 total input token cap (shared input + all questions; CLI safety ceiling `240,000`), `<= 1,000` questions (including permutations), 0 output tokens, no cross-request context caching or Batch API.
