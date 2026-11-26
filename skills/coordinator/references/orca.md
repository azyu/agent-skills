# Orca mechanics

Use only when `SKILL.md` (Runtime selection) selects Orca workers. For the commands, mail, and selection conditions, follow Orca's installed `orchestration` skill (`orca skills get orchestration`). This page only maps the roles. `O` is `"${ORCA_CLI_COMMAND:-orca}"`; `--environment local` keeps each command on this machine's Orca even when `ORCA_ENVIRONMENT` points elsewhere. Models come from the calling workflow (`SKILL.md`, Models); `<agent-for-model>` is `claude` for an Opus model and `codex` for a `gpt-*` model.

## Implementer

One writer worker in its own workspace (add `--item <n>` from an Orca bot):

```bash
O orchestration worker-start --environment local --worktree new-child --repo <project> --agent <agent-for-model> \
  --model <implementer-model> --keep-open --spec-file <frozen-spec.md>
```

Remediation goes to the same worker, never to a new one:

```bash
O orchestration send --environment local --to dispatch:<id> --subject "<fix request>" --body-file <findings.md>
```

## Verifier

Start it against the Implementer's worktree, named in the brief, with an observation-only prompt that asks for exercised steps, direct observations, and reproduction details. An existing worktree takes no creation flags:

```bash
O orchestration worker-start --environment local --worktree path:<implementer-worktree> --agent <agent-for-model> \
  --model <verifier-model> --spec-file <verifier-brief.md>
```

Orca sets the worker's permission mode, so the prompt is the only limit. Run `snap` (`SKILL.md`) on that worktree, into a directory outside it, before and after the Verifier turn. A nonzero `snap` exit or any difference invalidates the result and triggers Hold.

## Reviewer

Not an Orca worker. Run reviews from the coordinator session as `SKILL.md` (Reviews) says, because a worker's effective sandbox cannot be verified from its launch flags.
