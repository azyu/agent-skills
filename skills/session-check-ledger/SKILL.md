---
name: session-check-ledger
description: Use when the user wants to track which raw session markdown files were already checked, reviewed, prioritized, or canonicalized in a `_checked.md` ledger under a per-agent `Raw/sessions` directory.
---

# Session Check Ledger

Record checked raw session files in a per-directory `_checked.md` ledger so the same session does not get reviewed repeatedly.

## When to Use

- The user wants a checklist or ledger for `Raw/sessions/codex` or `Raw/sessions/claude`.
- The user asks to mark specific raw session markdown files as checked.
- The user wants `_checked.md` created or updated from session files.

## Workflow

1. Identify the raw session markdown files to record.
2. Choose a minimal status such as `priority`, `reviewed`, or `canonicalized`.
3. Add a short note that explains why the session was checked.
4. Run the bundled script. It will create `_checked.md` if missing and upsert rows by `session_id`.
5. Report the ledger path and the rows that changed.

## Commands

Infer the ledger from the session file parent directory:

```bash
python3 ~/.codex/skills/session-check-ledger/scripts/update_checked_ledger.py \
  --status reviewed \
  --note "3월 재분석 대상으로 확인" \
  "/absolute/path/to/2026-03-28_xxx.md"
```

Update several sessions at once:

```bash
python3 ~/.codex/skills/session-check-ledger/scripts/update_checked_ledger.py \
  --status priority \
  --note "우선 분석 대상" \
  "/abs/path/2026-03-28_xxx.md" \
  "/abs/path/2026-03-31_xxx.md"
```

Write to an explicit raw sessions directory:

```bash
python3 ~/.codex/skills/session-check-ledger/scripts/update_checked_ledger.py \
  --target-dir "$HOME/Raw/sessions/codex" \
  --status canonicalized \
  --note "legacy short filename 정리" \
  "$HOME/Raw/sessions/codex/2026-03-11_xxx.md"
```

## Notes

- The script updates only `_checked.md`; it does not modify the raw session file frontmatter.
- Rows are keyed by `session_id`, so rerunning the command updates the existing row instead of duplicating it.
- `checked_at` defaults to the current local date. Override it with `--checked-at YYYY-MM-DD` when backfilling.
- The default ledger is `<session file parent>/_checked.md`.
