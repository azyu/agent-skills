---
name: codex-session-summary
description: Use when the user wants Codex session logs grouped into daily Markdown summaries by project, especially from ~/.codex/sessions or archived session JSONL files.
---

# Codex Session Summary

Generate date-grouped Markdown summaries from local Codex session JSONL files.

## When to Use

- The user wants past Codex sessions summarized by date.
- The user wants summaries written under `~/.codex/summary/{project}/YYYY-MM-DD.md`.
- The user wants a specific day or project filtered from local session history.

## Workflow

1. Run the bundled script.
2. Pass `--date YYYY-MM-DD` when the user asks for a specific day.
3. Pass `--project <slug>` when the user wants a single project.
4. Report the output paths that were written.

## Commands

Generate all summaries:

```bash
python3 ~/.codex/skills/codex-session-summary/scripts/generate_summary.py
```

Generate one day:

```bash
python3 ~/.codex/skills/codex-session-summary/scripts/generate_summary.py --date 2026-04-01
```

Generate one day for one project:

```bash
python3 ~/.codex/skills/codex-session-summary/scripts/generate_summary.py --date 2026-04-01 --project example-app
```

## Notes

- Reads from `~/.codex/sessions`, `~/.codex/archived_sessions`, and `~/.codex/session_index.jsonl`.
- Writes summaries to `~/.codex/summary` by default.
- Uses Asia/Seoul local dates when grouping sessions.
- Skips malformed JSONL lines instead of aborting the whole run.
