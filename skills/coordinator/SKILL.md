---
name: coordinator
description: Role policy for splitting coding work across agents - Implementer, Verifier, Reviewer, single-writer contract, read-only reviews - and when lanes run as native subagents, Herdr panes or Orca workers. Use when a workflow or the user assigns roles to separate agents.
---

# Coordinator

Policy for a session that splits one piece of work across agents: who writes, who only observes or reviews, and which runtime runs each role. Mechanics live in `references/herdr.md` and `references/orca.md`. The launch commands there take each role's model from the calling workflow (Models below).

## Roles and authority

- **Coordinator** (this session): scope, frozen specs, raw-evidence and review-finding adjudication, integration. It never edits implementation or test files.
- **Implementer**: the only writer of implementation and test files. Its frozen prompt forbids issue/PR operations, commits, pushes, branch/history changes, destructive or external writes, nested subagents, and self-review.
- **Automated checks**: supervised processes, not agents. The exact command, exit code, and raw output are the evidence; an agent summary alone never counts.
- **Verifier**: a fresh context for runtime, browser, or acceptance observation only. It reports exercised steps, direct observations, and reproduction details, and never fixes.
- **Reviewer**: a fresh read-only context that reports findings only. A plan or diagnosis reviewer never satisfies the final review gate.

Set `worktree` to the absolute checkout path. Choose a temporary parent outside it. Follow the host’s storage rules, including any volume, capacity, containment, and probe checks. Set `TMPDIR` for this task to that verified directory. Before and after every Verifier or Reviewer turn, snapshot the target worktree and compare. A nonzero `snap` exit or any difference invalidates the result and triggers Hold:

```bash
snap() (  # snap <worktree> <out-dir>; nonzero exit = Hold
  w=$1 o=$2
  mkdir -p "$o" &&
  git -C "$w" rev-parse HEAD > "$o/head" &&
  git -C "$w" diff --binary > "$o/worktree.diff" &&
  git -C "$w" diff --cached --binary > "$o/index.diff" &&
  git -C "$w" ls-files -z --others --exclude-standard > "$o/untracked" || exit 1
  while IFS= read -r -d '' f; do
    if [ -L "$w/$f" ]; then t=$(readlink -n "$w/$f" && printf x) || exit 1
      printf 'link '; printf %s "${t%x}" | git hash-object --stdin || exit 1
    else git -C "$w" hash-object -- "$f" || exit 1; fi
  done < "$o/untracked" > "$o/untracked.hash"
)
d=$(mktemp -d "${TMPDIR:?}/snapshot.XXXXXXXX") || exit 1
snap "$worktree" "$d/before" || exit 1
# After the turn:
snap "$worktree" "$d/after" && diff -r "$d/before" "$d/after"
```

## Single writer

One implementation context per issue. Every implementation or test change, remediation included, returns to that same Implementer. If it cannot be resumed, Hold; never start a second writer or patch directly. Several lanes are allowed only for independent issues, each with its own labelled roles (`Implementer-<lane>`, `Reviewer-<lane>`).

## Runtime selection

Scope: the defaults and the review rule below apply to the Claude harness. In Codex, `github-autopilot` (Codex variant) decides the default path and the reviewer; this skill supplies only roles, authority, and the Herdr mechanics.

1. An explicit owner or repository request (Herdr, or Orca workers) wins.
2. Otherwise use native `Agent` subagents.
3. Orca workers follow the selection conditions in Orca's installed `orchestration` skill (explicit worker request, split code changes, another agent or its own workspace). Running inside Orca alone does not select them. See `references/orca.md`.
4. Use Herdr only when the user or repository explicitly requests it, or when the workflow records a concrete need for cross-process persistence, lifecycle/approval-state control, or cross-runtime relaying; `HERDR_ENV=1` alone never selects it. See `references/herdr.md`.
5. Inside a BB agent workspace with team support, use `bb team` (`.bb/teams/<team>.yaml`) for roles that persist across work packages. Check live status with `bb agent-board show <thread-id> --json`. These are BB workspace commands, separate from the Bitbucket CLI.

Report the routing actually used. Never silently downgrade a model or effort.

## Models

In Claude Code, resolve each role from the active workflow and the local `Model routing` table in `~/.claude/rules/tools.md`. Use these defaults for unspecified roles:

- Implementer and Verifier: Opus (owner rule: Opus does main and sub work). The `Model routing` frozen-spec route (Sol) applies only when a workflow asks for it.
- Screenshot-heavy Verifier: `gpt-6.1-terra`, `low`.
- Reviewer: `gpt-6.3-astra`, `high` for plans and architecture or `medium` for code.

In the Codex harness, the `github-autopilot` Codex variant's runtime contract supplies the models.

## Reviews (Claude harness)

Set `review_model` and `review_effort` to the resolved pair and `prompt` to the review brief. Outside Herdr, run each review from this session, not as an Orca worker, because an Orca worker's effective sandbox cannot be verified from its launch flags:

```bash
codex exec -m "$review_model" -c model_reasoning_effort="$review_effort" -s read-only "$prompt" </dev/null
```

If the selected reviewer is unavailable, use a fresh read-only Opus reviewer and report the fallback. Hold only when no read-only review of any kind can run.

## Lessons

Adapted from [Heyvhuang/copybook-skills](https://github.com/Heyvhuang/copybook-skills/tree/main/standalone/coordinator) `references/lessons.md` (MIT, © 2026 VOXYZ LABS LTD).

- A PASS from a gate, review, or check is evidence, not authorization to push, merge, or release.
- Completion = the worker's report plus your own check of the diff and of the checks it names. A hand-over is a claim.
- A change at a boundary (shared function, gate, interface) adds every caller's test suite: `rg` the changed symbol.
- Verify the test selection against the real diff. A name filter can skip every assertion and still exit 0.
- Before editing a failing test, decide on the exact base whether it is stale or a real behavior change. Edit it only when the new behavior is intended.
- Writer lanes branch from a freshly fetched base SHA and record that SHA.
- `git add` explicit paths, never a whole directory.
- Use `max` effort only on request, and state the expected duration.
