---
name: project-goals
description: Define, track, and verify measurable project outcomes (`G-<n>`) with baselines, targets, guardrails, and exact measurement methods in `GOALS.md`. Use when setting success criteria, planning work against metrics, checking pace, or verifying results before calling work done. Skip design tradeoffs (`design-principles`) and one-off hypothesis tests (`empirical-research`).
---

# Project Goals

Goals turn "done" and "better" into reproducible measurements with guardrails that prevent gaming. Prefer user or system outcomes over vanity metrics (lines of code, PR count, raw views).

Missing context files must not block unrelated work. Never initiate a setup interview unless the current decision depends on the missing information.

## Canonical file & SSoT

Store goals in `GOALS.md` at the repo root, or reuse an existing `docs/project-goals.md`. Keep one source of truth.

- `.context/STEERING.md` and `.context/PROJECT.md` cite `G-<n>` IDs only — never duplicate numbers or targets.
- `design-principles` owns tradeoff rules; `empirical-research` owns one-off experiment bars.

## Modes

### Define or refine

Use `templates/GOALS.md` when creating a new file. Keep project goals focused (no forced count quota). Add subsystem goals only when needed, tagged with the parent goal (`↑G-<n>`).

Every goal requires these fields:

- **Metric:** exact signal, unit, and counting rule (include failures and timeouts in the denominator).
- **Baseline:** measured value with date and commit, or `UNMEASURED`. Never fabricate a baseline.
- **Target:** threshold and deadline/milestone (mark unconfirmed targets as proposed).
- **Guardrail:** mandatory metric that must not worsen while chasing the target. Ask how a subsystem could look better while the whole project gets worse.
- **Method:** exact reproducible command, query, dataset, and run conditions.
- **Kill criteria (optional):** only for stoppable bets or experiments; omit on evergreen quality goals.

Rules:
- Absolute targets (e.g., `p95 < 200ms`) are allowed when baseline is `UNMEASURED`.
- **Relative targets (e.g., `30% faster`) and improvement claims are forbidden without a baseline measured by the same `Method`.**
- Humans approve changes to project-level targets. Never silently lower a target or narrow a dataset to pass.

### Plan

1. Name the `G-<n>` goal(s) the work serves and the guardrails at risk (or state honestly that it serves none).
2. Check **pace** (share of gap closed vs share of time elapsed), not just direction.
3. Surface conflicts with `PRINCIPLES.md` or another `G-<n>` instead of silently overriding either.

### Verify before done

1. Run the exact `Method` on final code under conditions comparable to the baseline. Repeat noisy measurements and report spread; do not cherry-pick the best run.
2. Never claim improvement without a same-`Method` baseline; report `UNMEASURED` with the blocker if a measurement cannot run.
3. A broken guardrail fails the task even if the target passes. Fix the regression or escalate with actual numbers.
4. Delete retired or met goals (git retains history) and never reuse retired `G-<n>` IDs.

## Avoid

- Vanity metrics that can rise without improving user or system outcomes.
- Comparing a warm local run against a cold run on different data or conditions.
- Weakening a test, threshold, or dataset to claim a passing result.

## Required output

Report measurements inline with this table (include affected guardrails):

| ID | Method | Before | After | Target | Guardrail |
| --- | --- | --- | --- | --- | --- |
| G-1 | `<exact command or query>` | `<val, date/commit or UNMEASURED>` | `<val>` | `<target>` | `pass` / `regressed (<val>)` |
