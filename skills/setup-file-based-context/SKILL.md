---
name: setup-file-based-context
description: Set up or maintain a lightweight `.context/` directory for project continuity, including PROJECT.md, STEERING.md, task tracking, and agent intake rules. Keep GitHub Issues as the task board when the repository uses it.
---

# Setup File-Based Context

## Overview

Create a small `.context/` coordination layer that helps future sessions resume work without rereading full transcripts or duplicating README/spec content.

Link to existing specifications, including files under `.specs/`. Keep requirements and design details in their original files.

## When to Use

Use when:

- Adding `.context` to a project.
- Porting context-management conventions from another repository.
- Updating project state after a phase change.
- Adding agent instruction file rules that tell future agents which context files to read.
- Splitting long-lived project knowledge into project summary, steering decisions, and, without an issue tracker, task status.

Do not use for:

- One-off notes that belong in chat only.
- User-facing install/use documentation; put that in `README.md`.
- Full implementation plans or specs; link to those instead.
- Domain glossary work; use a domain-modeling workflow for that.

## Standard Structure

Check repository instructions, existing boards and issue references to identify the source of task status. Open issues alone do not establish that GitHub Issues is the task board. Ask only if the evidence is ambiguous.

Create `.context/PROJECT.md` and `.context/STEERING.md`. Use one task board:

- When GitHub Issues or another tracker owns task status, link to that tracker. Skip `.context/TASKS.md`. Preserve an existing board until the user approves retiring it.
- For file-based tracking, add `.context/TASKS.md`.

### PROJECT.md

Purpose: current project summary and material state.

Include:

- Project name and one-sentence purpose.
- Current state.
- Major implemented capabilities.
- Major not-yet-implemented capabilities.
- Important related repositories or durable references.
- Verification commands.

Avoid:

- Full README content.
- Full architecture specs.
- Detailed task history.

### STEERING.md

Purpose: durable direction, constraints, and decision log.

Include:

- Current priority.
- Execution mode.
- Non-negotiable constraints.
- Target seams/interfaces if relevant.
- Decisions log with date, decision, rationale.
- Notes that should affect future sessions.

Avoid:

- Completed task lists.
- Step-by-step plans.
- Temporary thoughts.

### TASKS.md

For file-based tracking only.

Purpose: status board.

Include:

- Active phase/task table.
- Completed work with evidence.
- Verification results tied to task status.
- Pending tasks phrased as observable work.

Avoid:

- Full implementation plans.
- Long design discussions.
- Claims without evidence.

## Agent Instruction Intake Rule

Add or update the repository's existing agent instruction file. Prefer the file the project already uses instead of creating a parallel convention.

Common files include:

- `AGENTS.md`
- `CLAUDE.md`
- `GEMINI.md`
- another project-specific agent instruction file

Use the following intake order. Include only the task source that applies.

1. `.context/PROJECT.md` — current state and links to the project specs.
2. `.context/STEERING.md` — priorities, constraints, and decisions.
3. For GitHub Issues, read the linked issue and comments (`gh issue view <n> --comments`), or use `gh issue list` to find open work. For another tracker, use its project entry point. For file-based tracking, read `.context/TASKS.md`.

If the repository already has a context-intake section, merge instead of duplicating. If no agent instruction file exists, ask before creating one.

## Update Rules

Use these rules after adoption:

| Change | Update |
|---|---|
| Task starts/completes | The selected task board |
| Durable design decision | `.context/STEERING.md` |
| Active phase materially changes | `.context/PROJECT.md` and the selected task board |
| User-facing usage changes | `README.md` |
| Agent behavior rule changes | the active agent instruction file |

Updating a tracker is an external write. Follow the applicable approval rules.

## Workflow

1. Check the project's state and the selected task board.
2. Create or update the files in Standard Structure. Preserve unrelated edits.
3. Merge the intake order into the active agent instruction file.
4. Check that every intake reference resolves. Run the project's focused verification command if behavior changed.

## Quality Bar

A good `.context` setup is:

- Short enough to read at session start.
- Specific enough to prevent wrong next steps.
- Honest about what is not implemented.
- Linked to durable docs instead of copying them.
- Evidence-based for completed work.

## Common Mistakes

| Mistake | Fix |
|---|---|
| Copying README into PROJECT.md | Summarize state; link README. |
| Putting full plans in TASKS.md | Keep only task board and evidence. |
| Creating TASKS.md next to GitHub Issues | Keep task status in the issues only. |
| Adding constraints only to chat | Put durable constraints in STEERING.md. |
| Creating a parallel agent instruction file | Update the project's existing agent instruction file. |
| Forgetting required context intake | Add required read order. |
| Marking future work as done | Keep future work pending and evidence-free until verified. |
