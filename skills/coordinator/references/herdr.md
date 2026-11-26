# Herdr mechanics

Use only when `SKILL.md` (Runtime selection) selects Herdr. When that selection condition is met, matching this policy is the owner's stored authorization for Herdr use, even if the owner did not name Herdr in the request. Roles, authority, the single-writer contract, models, and the state check (`snap`) are in `SKILL.md`. Read `skill://herdr` for the installed CLI mechanics.

Models come from the calling workflow (`SKILL.md`, Models): replace each `<...-model>` and `<effort>`. A Codex-model Implementer or Verifier starts with `--kind codex -- -m <model> -c model_reasoning_effort=<effort>` and the sandbox the workflow sets. `<lane>` is the lane id (one lane: the issue number). Pane labels and agent names both carry it, because Herdr agent names must be unique.

## Preconditions

- Verify `HERDR_ENV=1` before issuing Herdr control commands.
- Follow the active repository's scope, issue, worktree, and verification rules. This reference does not weaken them.
- Use the workflow-created isolated worktree when one exists. Otherwise keep the current working directory unless the user requested another location.
- Read pane IDs from Herdr JSON responses instead of predicting them. Keep the coordinator pane focus with `--no-focus`. Create only the panes needed for the next settled stage.

## Pane labels

Label every new pane by role before starting its agent or command:

```bash
herdr pane rename <implementer-pane-id> Implementer-<lane>
herdr pane rename <frontend-checks-pane-id> "Frontend Checks-<lane>"
herdr pane rename <backend-checks-pane-id> "Backend Checks-<lane>"
herdr pane rename <verifier-pane-id> Verifier-<lane>
herdr pane rename <reviewer-pane-id> Reviewer-<lane>
```

## Deterministic pane state

Pane labels, occupants, and agent states are Herdr data. Query them with the bundled script instead of asking an agent or reading screens:

```bash
CO="$HOME/.claude/skills/coordinator"   # Codex: CO="$HOME/.agents/skills/coordinator"
python3 "$CO/scripts/status.py"
python3 "$CO/scripts/status.py" --require Implementer-<lane>=idle,done --require Reviewer-<lane>=idle,done
```

The script calls `herdr pane list` once, prints normalized JSON, and exits nonzero when a required label is missing or has a disallowed status. Keep the JSON as evidence. `unknown` is an observed state, never proof of completion. Diagnose a specific agent with `herdr agent get` and `herdr agent read` only when the state requires it.

## Implementer

Start one bounded writer in the isolated task worktree:

```bash
herdr agent start implementer-<lane> --kind claude --pane <pane-id> -- \
  --model <implementer-model> --permission-mode bypassPermissions
```

If the Implementer starts with the wrong permission mode, keep its context: note its session id (`/status` in the agent, or `herdr agent get`), dismiss any approval UI with `Esc` twice, enter `/exit`, then restart the same pane, agent name `implementer-<lane>`, and model with `--resume <session-id> --permission-mode bypassPermissions`.

## Automated checks

Tests, lint, builds, and static checks run in named process panes, not agent sessions.

- Start only after the Implementer settles.
- Record the worktree's HEAD and tracked diff (`git diff --binary`, `git diff --cached --binary`) before the checks and confirm the same state afterward. Generated or ignored build output is allowed; any unexpected tracked change invalidates the result.
- Independent stacks may use separate panes. Keep commands that share build directories or caches sequential unless the repository documents safe parallel runs.
- A confirmed failure returns to the same Implementer. After a fix, rerun every affected check and every full gate the project requires.

Use `herdr pane run`, `herdr pane wait-output`, and `herdr pane read --source recent-unwrapped` as `skill://herdr` documents.

## Verifier

The coordinator or a process pane starts the service and gives the Verifier its URL and a frozen observable checklist.

```bash
herdr agent start verifier-<lane> --kind claude --pane <pane-id> -- \
  --model <verifier-model> --permission-mode bypassPermissions
```

The prompt allows browser and runtime observation tools only and asks for exercised steps, direct observations, and reproduction details. `bypassPermissions` does not block writes, so run `snap` (`SKILL.md`) before and after the turn.

### Screenshot-heavy checks

When a check means reading many screenshots, a process pane captures them (for example a headless browser script) and a fresh read-only screenshot Verifier reads them:

```bash
herdr agent start verifier-<lane> --kind codex --pane <pane-id> -- \
  -m <screenshot-verifier-model> -c model_reasoning_effort=<effort> -s read-only -a never
```

Its prompt carries the frozen checklist and the screenshot paths. It returns observed facts per checklist item with the screenshot path for each fact, and no verdict. The coordinator judges pass or fail, opening a screenshot itself when a fact decides the outcome. Interactive flows that need judgment while driving the app stay with the interactive Verifier above.

## Reviewer

Start the final Reviewer only after implementation and verification settle.

```bash
herdr agent start reviewer-<lane> --kind codex --pane <pane-id> -- \
  -m <reviewer-model> -c model_reasoning_effort=<effort> -s read-only -a never
```

The prompt forbids file changes, issue/PR operations, commits, pushes, branch/history changes, tests, builds, fixes, and nested subagents. `-a never` removes prompts but adds no authority; `-s read-only` blocks filesystem writes. Run `snap` (`SKILL.md`) before and after every Reviewer turn. If the Reviewer starts with the wrong sandbox or approval mode, exit it and restart the same pane and agent name `reviewer-<lane>` with `codex resume <session-id>` plus the flags above.

## Fallback and scope

- If the Herdr route is unavailable, follow the active workflow's documented fallback and report the actual routing.
- During an issue-driven workflow, keep agent instructions, shared skills, and other changes unrelated to the selected work item out of that issue and PR. Report them separately.
