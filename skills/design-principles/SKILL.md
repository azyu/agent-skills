---
name: design-principles
description: Establish, apply, and update durable cross-task tradeoff rules (`DP-<n>`) in `PRINCIPLES.md`. Use when starting a project, resolving a recurring architecture or product conflict, reviewing a design against repo principles, or updating rules after a human override. Skip single-task choices (use `track-decisions` when available), numeric targets (`project-goals`), or testing unproven ideas (`empirical-research`).
---

# Design Principles

Durable decision rules that settle recurring tradeoffs without re-asking. A principle picks a side and names what it gives up. If a rule rejects no plausible alternative, cut it or sharpen it.

Missing context files must not block unrelated work. Never initiate a setup interview unless the current decision depends on the missing information.

## Canonical file & SSoT

Store principles in `PRINCIPLES.md` at the repo root, or reuse an existing repo principles document. Keep one source of truth.

- `.context/STEERING.md`, `.context/PROJECT.md`, and `docs/adr/` cite `DP-<n>` IDs only — never duplicate rule prose.
- `track-decisions` (when available): owns choices within a single task. Propose a `DP` candidate only after the same choice recurs across 2+ tasks.
- `correct` (when available): owns mechanical enforcement via architecture, types, lint, or tests. When a rule is completely enforced with no judgment or exception left, verify references, delete the `DP`, and never reuse its ID.
- `domain-modeling` (when available): owns glossary (`CONTEXT.md`) and one-off hard-to-reverse ADRs (`docs/adr/`).

## Modes

### Create or mine

1. Inspect code, configs, `git log` (and `gh pr` if useful), and any prior `setup-project` answers.
2. For new projects with little history, ask one tradeoff question at a time and offer two concrete scenarios if the user is stuck.
3. Draft concise, stable `DP-<n>` entries using `templates/PRINCIPLES.md`. Each requires:
   - **Rule:** when X conflicts with Y, choose X.
   - **Gives up:** the concrete cost knowingly accepted (no slogan rules).
   - **Exception:** when the rule yields, or `none known`.
   - **Evidence:** file path, commit, PR, or explicit user choice.
4. Add `## Always ask me first` for irreversible, high-stakes, or value-judgment decisions.
5. Place unapproved or inferred rules under `## Draft`. Never promote a rule out of `## Draft` without explicit user confirmation, and never cite `## Draft` as settled authority.

### Apply

1. Load `PRINCIPLES.md` before proposing options.
2. Cite only the 1–3 confirmed `DP-<n>` rules that actually change the choice.
3. If principles conflict, follow the file's priority order or surface the unresolved tension. Do not silently override `PRINCIPLES.md` or `GOALS.md`.
4. If no confirmed principle covers the tradeoff, make the reversible call, note it as a candidate gap, and continue.

### Learn from overrides (2-way)

When a user rejects or reverses a decision made under existing rules, classify it two ways:

1. **Amend or add a rule:** propose the wording change, first check whether the edit would flip any past decision the user approved, and apply only after user confirmation.
2. **One-off exception:** record a scoped exception on the affected `DP-<n>` with reason, date, and approver.

Never reuse retired `DP-<n>` IDs. Keep existing IDs stable when editing in place.

## Avoid

- Slogan rules that no sensible option would violate (e.g., "write clean code").
- Treating accidental legacy patterns as confirmed user principles without sign-off.
- Duplicating rule prose into `.context/STEERING.md`, `docs/adr/`, or global skills.

## Required output

End any decision or update with these three items:

- **Decision:** chosen option (or proposed `DP-<n>` diff).
- **Principles applied:** confirmed `DP-<n>` IDs that changed the choice, or `none — candidate gap`.
- **Tradeoff accepted:** the specific cost given up (or conflict/exception raised).
