# Skill exposure

Skillshare links user skills in merge mode. Each machine owns its `~/.config/skillshare/config.yaml`. The dotfiles installer seeds missing settings from `defaults/skillshare/config.yaml` on first use. Later installs preserve local changes. Set `sources.skills` to this checkout's `skills` directory and select skills in each target's `skills.include`. Use `~` for the home directory.

| Target | Directory | Selection |
|---|---|---|
| Claude Code | `~/.claude/skills` | Shared skills and the Claude Code list |
| Codex | `~/.codex/skills` | Shared skills and the Codex list |
| Antigravity | `~/.gemini/config/skills` | Shared skills on hosts with this target enabled |

Reserve `~/.agents/skills` for independently installed skills. Other clients that discover this directory need their own configuration to access the skills above.

## Layout and verification

- Match each directory name to the `name` in `SKILL.md`. Use `target_naming: standard` to expose that name.
- Keep one source per shared skill, including `recap`. For `github-autopilot` select only `_variants__claude__github-autopilot` or `_variants__codex__github-autopilot` for the corresponding target.
- Preview with `skillshare sync --global --dry-run --json`. Check for unexpected replacements and removals before `skillshare sync --global`. Verify with `skillshare diff --global --no-tui` and the receiving client's skill list.
- When moving a target, back up its manifest and the links it owns. A target path change leaves the old directory outside the new sync. Keep local files and links owned by other installers intact.

## Receiving updates

1. In the skills checkout, run `git status --short --branch`. Start on a clean `main` tracking `origin/main`.
2. Run `git fetch origin main` and inspect `git log --oneline HEAD..origin/main`. Stop if `git merge-base --is-ancestor HEAD origin/main` fails. Resolve local commits separately.
3. Review `git diff HEAD..origin/main` before `git merge --ff-only origin/main`. Existing symlinks expose updated files immediately.
4. Preview, sync, and verify as described above. A Git update leaves the local checkout path and target lists intact. Add new skills to those lists explicitly.

For routine updates, `skillshare pull --global --dry-run` previews the operations. `skillshare pull --global` combines the Git pull with a sync. Use the separate steps when you need to inspect changes before they take effect.

## Shared skills

| Skills | Purpose |
|---|---|
| `setup-project`, `track-decisions` | First-run interview and a record of implementation decisions |
| `design-principles`, `project-goals`, `empirical-research` | Durable tradeoff principles, measurable goals with guardrails, and empirical proposal checks |
| `write-readme`, `blind-panel` | README work and independent reviews or playtests |
| `blast-radius`, `correct` | Change impact and prevention of recurrent mistakes |
| `recap`, `setup-file-based-context` | Handoff and project continuity, with task status in one place |
| `ak-plain`, `prior-art` | Writing and prior work |
| `coordinator`, `herdr` | Role separation and runtime coordination when authorized |

## Runtime-specific skills

| Target | Additional skills |
|---|---|
| Claude Code | `github-autopilot` (Claude), `codex-review`, `task-autopilot`, `explain-changes`, `release-notes`, `anti-slop` |
| Codex | `github-autopilot` (Codex), `humanizer`, `jira-autopilot`, `obsidian-cli`, `oracle-research`, `session-resume`, `setup-github-issue-based-context`, `codex-session-summary`, `session-check-ledger`, `swiftui-design` |

`anti-slop` is user-invoked only. Keep `humanizer`'s upstream attribution and license. Session data, summaries, ledgers, caches and credentials stay outside the skills repository.

## Optional selections

- Enable `gemini-decisions` only for targets on a host with `gdec` on `PATH`. The CLI enforces the local caller policy.
- Enable `generate2dmap` and `generate2dsprite` together for Codex game work. Their processors use Pillow and NumPy. Keep generated assets in the project.
- `visual-explainer` is a vendored MIT skill by Nico Bailon. Keep its LICENSE, prompts, templates, and references. Enable it where browser-based diagrams are wanted.
- `rederive` is an opt-in codebase learning workflow.
- Leave `explain-diff-html`, `explain-quiz`, `explain-playground`, `autoresearch`, `kb-wiki`, and `godot-wiki` out of the global lists. Prefer the project's own tools and the existing knowledge-base guidance.
