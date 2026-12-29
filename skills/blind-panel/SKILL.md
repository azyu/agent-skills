---
name: blind-panel
description: Coordinate a blind review or playtest. Use when the user requests independent evaluations, a parallel review panel, multi-persona playtests, or a comparison of independent reports.
---

# Blind Panel

Keep each review private until collection ends. Then compare the evidence and prioritize actions.

## Choose a review method

Use authorized subagents, separate sessions, or independently prepared reports. For new reviews, give each reviewer a fresh context with the same brief and target, plus its assigned perspective. Run reviews in parallel when possible. If reviews run sequentially, keep contexts separate and say so.

If you cannot isolate reviewers, provide a reusable review brief and invite independent responses. Label any assessment you make yourself as a single review. Multiple personas in one conversation count as one reviewer.

## Protocol

1. Fix the target version, scope, and rubric. Ask each reviewer for a verdict, top findings, severity, and concrete evidence such as file locations or reproduction steps.
2. Give each reviewer a private reply channel. Require read-only work. Prohibit destructive actions, shared scratch notes, and access to other reviews or earlier conclusions.
3. Wait for every review to finish, fail, or time out before sharing findings. Record failed, timed-out, contaminated, or unsupported reviews and exclude them from consensus. If fewer than two valid independent reviews remain, report the limitation and withhold a panel verdict.
4. Group findings supported by at least two independent reviewers. Explain disagreements and retain severe findings from one reviewer when the evidence supports them. Present actions in a table with columns for priority, finding, reviewers, evidence, and recommended action.

## Presets

- For code reviews, consider correctness and edge cases, architecture and simplicity, security and permissions, tests and observability.
- For playtests, consider onboarding, game feel, difficulty and pacing, HUD readability, bugs and softlocks, progression and replay value. Distinguish hands-on play from inspection of screenshots or code.
