---
name: correct
description: "Eliminate recurring agent mistakes structurally instead of piling on prose rules. Escalate through architecture, types, lint/CI checks, tests, and docs last; prove each guard fails on a real past mistake and keep a rule-to-enforcement table. Use when the same mistake repeats or the user asks to prevent recurrence."
---

# Correct

When agents repeat the same mistake in a repo, change the repo so the next agent cannot make it.

Assume every contributor sees only the files it opened, copies the nearest example, and takes the shortest path that compiles. Design the repo so a change that looks right locally is right for the whole repo.

## 1. Find the mistake classes

Inspect recent commits, reverts, review comments, agent instruction files (`AGENTS.md`, `CLAUDE.md`), and workaround comments. Group recurring issues into classes. A class qualifies once it has happened twice.

## 2. Fix at the highest level that works

Work strictly top-down and stop at the highest level that prevents the mistake:

1. **Architecture.** Give each piece of state one owner and each task one supported path. Hide internals so the wrong import or API fails. Replace hand-synced lists or duplicated rules with one source of truth. Delete old patterns and dead code an agent could copy.
2. **Types.** Make the invalid state unrepresentable so bad code fails to compile or type-check.
3. **Lint / CI / wrapper check.** If bad code still compiles, add a lint rule, pre-commit hook, CI check, or runner wrapper check whose error message names the exact file, type, or function to use instead. If the pattern already exists in legacy code, fail on newly added occurrences (ratchet).
4. **Tests.** Test the real behavior and boundary conditions (e.g., failing when 0 tests run). Fix or remove tests that still pass when the target behavior breaks, or break on internal refactors.
5. **Docs / agent rules (last resort).** Only for judgment calls that cannot be encoded structurally. Adding bolder prose or duplicating the same warning across multiple docs does not fail loudly when skipped; if a structural fix works, use only the structural fix.

## 3. Prove the guard

For each guard you add or recommend:
- Prove the check fails on a real past mistake (reproduce the bad pattern or replay the broken commit/output) and passes on the fixed form.
- Run the exact same command locally and in CI so local checks match merge gates.
- Any exception lives inline on the offending line with a reason, expiry date, and owner approval.

## 4. Keep a rule-to-enforcement table

Maintain a compact table in the repo's single agent instruction file (`AGENTS.md` or `CLAUDE.md`) pairing each rule with what enforces it:

| Rule | Enforced by |
|---|---|
| Read settings through the typed config module | Lint rule + CI check |
| Reject empty/zero-case runner runs | Test runner wrapper exit code |

- When a mistake repeats and its rule already exists with `docs only` (no enforcement), escalate it to the highest structural level in the same change instead of expanding the prose.
- Drop a rule from the table once architecture or types make the mistake impossible.

## Reply format

For each mistake class, state:
- **Evidence** (where it repeated and why current docs/checks missed it)
- **Chosen level** (architecture / types / lint-CI / test / docs) and concrete enforcement design
- **Why higher levels did not apply**
- **Proof plan** (how to verify the check fails on the real past mistake)
