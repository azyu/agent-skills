---
name: task-autopilot
description: Carry one change request that has no tracker ticket to an open PR through the shared autopilot pipeline (plan → Codex astra plan review → Opus implementation → test, build, typecheck → commit → Codex sol final review → push, PR, CI). Use only when one message both names a change not yet made and asks for it to reach a PR or push — "고쳐서 PR 올려줘", "1, 2번 적용해서 PR 올려줘", "…만들고 PR까지 진행해줘", "task autopilot", "/task-autopilot". Not for wrapping up changes already made in this session ("커밋하고 PR 올려줘", "응 PR까지 올려줘", "커밋/push/pr"): commit and open the PR directly. A request naming a Jira key or link goes to jira-autopilot; picking a GitHub issue goes to github-autopilot. Not for explanation, review, or diagnosis requests.
---

# Task Autopilot (Ticketless Change Pipeline)

Take one change request from the conversation and carry it to an open PR with green CI.

**Roles**: driving, verification, commits, and the PR = this session (Opus) / implementation =
anonymous Opus subagent with a frozen spec / plan review = Codex `gpt-6.2-astra`, medium effort /
code review = Codex `gpt-6.2-sol`, high effort, as the final review of the commit / architecture
escalation on a recurring finding class = Fable and Codex `gpt-6.2-astra`, high effort / third
opinion on a finding evidence cannot settle = `gemini-4-carbon` through `agy`, once. The implementer
never reviews its own work. Routing source: `~/.claude/rules/tools.md` "Model routing".

**Repository rules win.** Read the repo's `AGENTS.md` first. Its branch, commit, PR-title,
test, build, and Definition of Done rules replace the generic ones in the pipeline.

**Which pipeline file.** This skill is pre-processing, bindings, hooks, and boundaries around a
shared pipeline (stages P1–P7). In a repo that ships `.claude/skills/jira-autopilot/PIPELINE.md`
(lxp_services), run that file: it holds the measured gate rules for that repo. Otherwise run
`PIPELINE.md` next to this file. `scripts/check-pipeline-skeleton.sh` checks that the two keep the
same stage headings.

## 0. Size check

If the change has no behavior change and fits in one obvious edit (a typo, a doc sentence, a
single config value), say so, make the edit, and ask before committing. Run the pipeline for
everything else.

## 1. Preflight

- `codex` is on PATH. `agy` is needed only for the optional `gemini-4-carbon` third opinion in
  P5 step 3; before declaring it unavailable, ask the user to run `! agy models`.
- The repo's own preflight scripts, when present (lxp_services:
  `.claude/skills/jira-autopilot/scripts/preflight.sh` and `verify-codex-review-gate.sh`). Report
  `BLOCKED` lines and stop.
- The astra medium plan-review command was checked by a live run on 2026-12-02: stderr showed
  `model: gpt-6.2-astra`, `sandbox: read-only`, `reasoning effort: medium`. Re-check it the same way
  after changing the command.

## 2. Intake

- The request source is the user's message plus anything it links (Slack, Confluence, a file).
- Pick a slug: lowercase `[a-z0-9-]`, at most 40 characters. Every path in the pipeline uses it
  through `<id>`, so pick another when `ls /tmp/task-<slug>-*` finds files from an earlier request.
- Verify the premise against the code on `origin/<default branch>` with `git grep -n`. If it does
  not hold, report that and stop.
- If the request leaves a decision open that changes the result materially, ask the user now.

## 3. Run the pipeline

Run the pipeline file chosen above, P1 through P7, with these bindings and hooks.

| Binding             | task-autopilot                                                                                                                                                                                                                                                                 |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `<id>`              | `task-<slug>`                                                                                                                                                                                                                                                                  |
| Requirements source | the user's message verbatim plus the links it gives, copied into the plan                                                                                                                                                                                                      |
| Success criteria    | the plan's observable success criteria                                                                                                                                                                                                                                         |
| PR title key        | a ticket key from another tracker named in the request, if any; it goes at the start of the title's `<description>` part                                                                                                                                                       |
| Branch name         | the repo's prefix convention                                                                                                                                                                                                                                                   |
| Plan file           | `~/.claude/plans/task-<slug>.md`                                                                                                                                                                                                                                               |
| `범위 밖` action    | a review finding (P5 step 3): a line in the final report, or a record in the repo's backlog tool when it has one and that tool writes to no issue tracker (lxp_services' `backlog` skill writes Jira tickets: report only); the run continues. A CI failure (P7 step 4): Hold. |

A hook that records something appends it to the final report; what the jira entry writes as a
ticket comment is a report line here.

- `H-stage`: none.
- `H-plan`: none beyond the plan file; the user is present.
- `H-class`: the class list stays in the plan file; report it when P5 step 4 fires.
- `H-escalation`: a report line with the outcome, and on a dismissal the record it rests on.
- `H-hold`: stop and report to the user the decision needed, the options, a recommendation with
  its reason, the progress so far, the branch, and the review ledger — and, after the complexity review's exit 3,
  the `git rev-parse HEAD`, `git status --short` and stderr record P6 step 1 requires. Do not push,
  whatever the reason. If P7 already opened a PR, leave it open and say in the report why it is not mergeable.
  Then end the run.
- `H-pr`: none.
- `H-done`: report what changed and why, verification evidence, the plan-review and sol results,
  the complexity-review verdict, CI result, PR link, and remaining work, leading with any
  dismissal.

## Execution boundaries

Invoking this skill pre-authorizes: local edits, tests, builds, and lint; creating, committing, and
pushing a feature branch; opening a PR; delegating implementation to Opus and reviews to Codex
(and the optional carbon third opinion to agy); running the `anti-slop` complexity review in a headless `claude -p` session.

Still prohibited: commit or push to the default branch; merging a PR; deploying; running a shared
DB migration; rebase, force-push, or history rewrite; changes outside the request's scope (report
them, or record them with the repo's backlog tool when it has one and it writes to no issue tracker).
