---
name: empirical-research
description: Test a new ask, feature, dependency, or disputed claim against `PRINCIPLES.md`, `GOALS.md`, and observable evidence using the cheapest check that could disprove it. Use before costly, risky, or uncertain work and when choosing between approaches with unproven tradeoffs. Skip approved routine edits and simple fact lookups.
---

# Empirical Research

Find the cheapest check that could prove an idea wrong and run it first. Stop after the verdict unless implementation was also requested.

Missing context files must not block unrelated work. Never initiate a setup interview unless the current decision depends on the missing information; otherwise state explicit criteria and labeled assumptions.

## Adjacent skills (optional, when available)

- `prior-art`: search existing tools/OSS before building. Its `adopt` is a hypothesis; empirical research sets the final verdict.
- `blast-radius`: assess change impact across callers and systems.
- `oracle-research`: run heavy external lookup. Treat its output as a secondary source and cross-check primary sources.

## Workflow

1. **Frame and pre-register the bar.**
   Restate the ask as a falsifiable claim against `PRINCIPLES.md`, `GOALS.md`, and the simplest alternative (including doing nothing). Before inspecting results, write a one-line bar:
   - `Yes if:` observable outcome meeting the target without breaking guardrails.
   - `No if:` observable result that disproves the claim or breaks a guardrail.

2. **Desk-check principles.**
   Check confirmed `DP-<n>` rules only — never `## Draft`. A clear violation of a confirmed `DP-<n>` yields an immediate `reject` or compliant `adapt` with no code run needed.

3. **Run the cheapest discriminating check.**
   Use the lowest sufficient rung and stop once decided:
   - Lookup primary docs, specs, or installed source for the pinned version.
   - Measure current behavior / baseline on existing code.
   - Timeboxed isolated spike in a temp directory or worktree:
     - Never edit committed manifests or lockfiles during a spike.
     - Clean up temporary files once evidence is captured.
   - Offline eval or shadow slice against fixed inputs.

   Evidence order: **direct execution > versioned primary docs > everything else**.
   - Never base a verdict solely on third-party posts or memory.
   - Record failed runs and separate observation from interpretation.

4. **Decide by evidence type.**
   - **Confirmed `DP-<n>` violation:** `reject` or `adapt` without running code.
   - **Versioned, dated primary doc proving a feasibility or API limit:** valid verdict for feasibility/limit claims. Runtime and performance claims still require live execution output.
   - **Unverified empirical claim:** do not invent a fifth verdict and do not use `ask` as an escape hatch. Set `Evidence: unverified`, withhold the verdict, and name the cheapest check to run next.
   - **`ask`:** reserved strictly for human value or tradeoff decisions where no cheap check remains.

5. **Record proportionately.**
   Keep cheap, reversible checks in chat. Write costly, hard-to-reverse, or reusable findings as an immutable dated note in `docs/research/YYYY-MM-DD-<slug>.md` using `templates/research-note.md`. Propose principle/goal edits separately; never modify them unilaterally.

## Avoid

- Treating approval to research as approval to implement.
- Adjusting the pass/fail bar after seeing results.

## Required output

Lead with the verdict (or withheld state):

- **Verdict:** `adopt` | `adapt` | `reject` | `ask` (or `Evidence: unverified — verdict withheld`)
- **Bar (pre-registered):** `Yes if:` ... / `No if:` ...
- **Evidence:** exact command + observed output, or versioned dated primary source
- **Best case against:** strongest counterargument or counter-evidence
- **Reconsider if:** concrete observation that would flip the call
- **Next step:** single concrete action (or cheapest check if unverified)
