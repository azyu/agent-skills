# Skill exposure

Skills in `skills/` reach Claude Code (`~/.claude/skills`) and Codex (`~/.agents/skills`) through
[skillshare](https://github.com/runkids/skillshare) in merge mode. Exposure is opt-in: a skill reaches a
target only if its flat name is in that target's `include` list in `~/.config/skillshare/config.yaml`
(outside this repo). A new skill stays hidden until it is added there and `skillshare sync` runs.

## Layout rules

- Target entries are named by the source directory (`target_naming: standard`), and skillshare skips a
  skill whose directory name differs from its frontmatter `name`. Keep them equal.
- A skill that needs different content per tool lives in `skills/_variants/<claude|codex>/<name>/`;
  its flat name for `include` is `_variants__<tool>__<name>`. skillshare's own variant routing only
  works for tracked repos, not a local source.

## Shared project skills

All targets use `setup-project` for the first-run interview and `track-decisions` to record implementation choices.

Codex alone uses `blind-panel` for isolated parallel reviews and playtests with independent evaluations before synthesis, and `write-readme` to draft and revise READMEs using public repository examples. Add Claude exposure for `blind-panel` once used there.

## Who gets what, and why

| Skill | Claude | Codex | Reason |
|---|---|---|---|
| recap, setup-file-based-context, herdr, coordinator, ak-plain | yes | yes | |
| github-autopilot | yes | yes | Per-tool variants under `_variants/`. |
| bitbucket-cli | yes | yes | Re-exposed to Claude 2026-09-21. The directory and `name` are `bitbucket-cli`, not `bb-cli`, so lxp_services' project skill `.claude/skills/bb-cli` still takes precedence. Covers Bitbucket repos outside lxp. |
| prior-art | yes | yes | "I want to build" requests mostly start in Codex sessions. |
| blast-radius | yes | yes | Pre-merge impact audit beyond grep with confidence ladder and real-code proof; useful in both Claude and Codex review/dev sessions. |
| correct | yes | yes | Structural recurrence prevention (architecture → types → lint/CI → tests → docs) with rule-to-enforcement table; shared across Claude and Codex. |
| release-notes | yes | no | Release work happens in Claude Code; add Codex once used there. |
| codex-review | yes | no | Adapter for Claude Code calling Codex as reviewer; meaningless inside Codex. |
| task-autopilot | yes | no | Claude Code drives Codex and agy as reviewers; meaningless inside Codex. |
| explain-changes | yes | no | |
| anti-slop | yes | no | Runs Detector and Verifier through Claude Code's `Agent` tool; user-invoked only (`disable-model-invocation`). Repo-specific exceptions live in each repo's `.claude/anti-slop.md`. |
| session-resume | no | yes | 0 Claude invocations in 92 transcripts (2026-07–08); `recap` covers the same purpose in Claude. |
| oracle-research | no | yes | 0 Claude invocations in 92 transcripts; 528-char description is costly per session. Re-expose once used. |
| obsidian-cli | no | yes | Claude already has the identical `obsidian:obsidian-cli` plugin skill. |
| jira-autopilot | no | yes | lxp_services' `.claude/skills/jira-autopilot` is canonical for Claude; Codex does not read project skills. |
| setup-github-issue-based-context | no | yes | One-time per-repo bootstrap; low trigger rate for its resident cost. |
| humanizer | no | yes | Vendored from blader/humanizer (MIT, SKILL.md only; refresh by re-copying and checking `metadata.version`). Writing-only, never triggers in coding work. |
| rederive | no | yes | Socratic codebase learning; trial in Codex before exposing it to Claude. |
| explain-diff-html | no | no | lxp_services' `.claude/skills/explain-diff-html` is canonical. |
| explain-quiz, explain-playground | no | no | Sub-steps of the explain-diff-html flow, which already covers them. |
| autoresearch | no | no | Only for metric-driven optimization loops, none so far; 538-char description is the largest. |
| kb-wiki, godot-wiki | no | no | Deliberately unexposed; `~/.claude/rules/tools.md` carries the kb-wiki hook instead. |
