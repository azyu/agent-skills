---
name: codex-review
description: Use when the user asks for an independent Codex code review or adversarial review of local git changes while working inside a Herdr pane. Runs `codex exec review` in a dedicated sibling pane so the review is watchable live, returns the report, and closes the pane.
---

# Codex Review in a Herdr Pane

Runs Codex's built-in reviewer as a process in its own Herdr pane. The pane gives live
visibility while the review runs; the report is read from a file, so a long review is
never truncated by pane scrollback. The pane closes on success and stays open on failure.

This is review-only. Do not fix issues, apply patches, or announce upcoming changes.
Return the report verbatim.

## Preconditions

- Use a sibling pane only when Herdr is authorized and available (`HERDR_ENV=1`, `HERDR_PANE_ID`, and both tools on `PATH`). Work inside the requested Git repository.
- Otherwise report the foreground fallback. Preserve the requested scope and resolved model. For example, for uncommitted changes with the default profile:

  ```bash
  codex exec review --uncommitted -m gpt-6.3-astra -c 'review_model="gpt-6.3-astra"' -c model_reasoning_effort=medium -c 'sandbox_mode="read-only"'
  ```

  For custom framing, use `codex exec -s read-only` with the resolved model and effort, the scope in the prompt, and the requested focus or adversarial brief.

## Run it

```bash
~/.claude/skills/codex-review/scripts/codex-pane-review.sh --uncommitted
```

That path is the skillshare-managed symlink; `skill://` URLs do not resolve in a shell.

The script splits a sibling pane, runs the review, prints the report to stdout, and
closes the pane. Return its stdout verbatim.

Scope — pick one, default `--uncommitted`:

| Flag             | Reviews                                 |
| ---------------- | --------------------------------------- |
| `--uncommitted`  | staged + unstaged + untracked           |
| `--base <ref>`   | changes against a base branch, PR-style |
| `--commit <sha>` | changes introduced by one commit        |

Options: `--mode adversarial` swaps in the challenge-the-design framing from
`references/adversarial-prompt.md`; `--focus "<text>"` appends reviewer instructions;
`--model <name>` overrides the Codex model (default `gpt-6.3-astra`); `--effort <level>`
overrides reasoning effort (default `medium`); `--keep-pane` leaves the pane open;
`--timeout-ms <n>` raises the 15-minute default.

Exit code is Codex's own. On a nonzero exit the script keeps the pane open and prints the
report path on stderr — hand both to the user rather than retrying blindly.

### Model selection

Resolve the final Codex reviewer from the local `Code review` row in `~/.claude/rules/tools.md`. Pass `--model` and `--effort` to the script when that pair differs from `gpt-6.3-astra` and `medium`. For foreground built-in review, set `-m` and `review_model` to the same model. Honor any host rules for `TMPDIR` before starting.

On a capacity failure, wait and retry, or name another model listed in
`~/.codex/models_cache.json`. Do not guess a model name.

## Three behaviors this script works around

All three were observed directly on 2026-08-11 against codex-cli 0.147.0 and herdr 0.8.0;
none is documented upstream, and code that ignores any of them fails silently or
misleadingly rather than loudly.

**`codex exec review` refuses a PROMPT argument alongside every scope flag** —
`--uncommitted`, `--base` and `--commit` alike, each with
`error: the argument '<flag>' cannot be used with '[PROMPT]'`. So the built-in reviewer
cannot take custom framing at all. A run carrying `--mode adversarial` or `--focus`
therefore goes to plain `codex exec` instead, with the scope restated in prose
(`git show <sha>`, `git diff <base>...HEAD`, or the working-tree commands) so the agent
reads the same diff. Native `--mode review` keeps using `codex exec review`.

**`codex exec` fires SessionStart hooks**, so anything registered there runs against the
review pane, and any SessionStart hook added later inherits the same exposure. The script
labels its pane `codex-review` (or `codex-adversarial`) for readability.

**`herdr pane wait-output --match` also searches the echoed command line.** A completion
sentinel written intact into the command text matches the moment the command is typed,
before the review starts. The script emits `echo "CODEX""_PANE_DONE rc=$?"`, so the marker
exists only in the output, never in the echoed command.

## Self-review

The run is synchronous and visible in the pane; there is no background job to poll.

Reviewing code that Codex itself wrote with this skill alone is self-review; get a second
reviewer for that case.
