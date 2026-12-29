---
name: blind-panel
description: Run an isolated multi-agent review or playtest panel where each reviewer evaluates independently before synthesis. Use when the user asks for independent/blind parallel reviews, multi-persona playtests, or consensus checks without anchoring bias.
---

# Blind Panel

Coordinate independent parallel evaluations without cross-contamination, then synthesize agreements, conflicts, and prioritized actions.

## Protocol

1. **Freeze the target and rubric** before launching any reviewer: exact ref/commit/build or artifact path, what is in scope, and the output schema (verdict, top findings, severity, concrete evidence).
2. **Isolate each reviewer**:
   - Launch all reviewers in parallel with identical target context and distinct lenses/personas if requested.
   - Give each reviewer a separate read-only prompt and its own output path (e.g., `/tmp/blind-panel/<run-id>/<reviewer>.md`) or isolated reply channel.
   - Forbid reading sibling outputs, shared scratch summaries, or prior panel notes until phase 2.
   - Reviewers never edit source files or run destructive commands.
3. **Collect before revealing**: wait until every reviewer has submitted (or timed out/failed, recorded explicitly). Never summarize partial results back to running reviewers.
4. **Synthesize**:
   - **Consensus**: findings raised independently by 2+ reviewers (highest signal).
   - **Divergence**: conflicting verdicts or trade-offs, citing which lens saw what and why.
   - **Unique high-severity catches**: single-reviewer findings backed by concrete reproduction or line-level evidence.
   - **Prioritized action table**: `Priority | Finding | Reviewers | Evidence | Recommended Action`.
   - Flag any reviewer that read another's output, failed, or returned no evidence as invalidated rather than counting it as PASS.

## Presets

- **Code review lenses**: correctness/edge cases, architecture/simplification, security/permissions, tests/observability.
- **Game playtest lenses**: first-time player (onboarding/clarity), core loop/game feel, difficulty/pacing, UI/HUD readability, bug/softlock hunting, replayability/progression.

## Runtime

- In BB: use `bb team` (separate executor roles) or `workflows` for parallel fan-out; inspect progress with `bb agent-board show <thread-id> --json`.
- Outside BB: use native parallel subagents or read-only review commands following `coordinator`.
