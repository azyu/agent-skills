---
name: task-autopilot
description: Carry one change request that has no tracker ticket to an open PR through a gated pipeline (plan → Codex astra plan review → Opus implementation → commit → Codex sol final review → push, PR). Use only when the user asks for the change to reach a PR or push — "고쳐서 PR까지 올려줘", "PR까지 해줘", "끝까지 해서 PR 올려", "task autopilot", "/task-autopilot". A request naming a Jira key or link goes to jira-autopilot; picking a GitHub issue goes to github-autopilot. Not for explanation, review, or diagnosis requests.
---

# Task Autopilot (Ticketless Change Pipeline)

Take one change request from the conversation and carry it to an open PR with green CI.

**Roles**: driving, verification, commits, and the PR = this session (Opus) / implementation =
anonymous Opus subagent with a frozen spec / plan review = Codex `gpt-6.2-astra`, medium effort /
code review = Codex `gpt-6.2-sol`, high effort, as the final review of the commit. The implementer
never reviews its own work. Routing source:
`~/.claude/rules/tools.md` "Model routing".

**Repository rules win.** Read the repo's `AGENTS.md` first. Its branch, commit, PR-title,
test, build, and Definition of Done rules replace the generic ones below.

**In a repo that ships `.claude/skills/jira-autopilot/SKILL.md`** (lxp_services), that file holds
measured gate rules this file does not repeat. Read and apply, with the ticket mapping below:
Section 4 steps 1 and 5; Section 5 "Delegation Method" (worktree, branch, `pnpm test`/`build`/
`typecheck` re-verification); Section 6 step 2 (sol command and its notes), step 3 (ledger and
`범위 밖` conditions); "Shared Execution Rules for Review Gates"; Section 8 steps 1 and 4 (diff size,
CI classification); and its `scripts/preflight.sh` and `scripts/verify-codex-review-gate.sh`.
Ticket mapping: skip Sections 0–2, Progress Markers, the 8.3 explainer, and every ticket write;
"ticket requirements" = the user's request copied into the plan; a ticket comment or label = a line
in the final report; "Hold per Section 7" = section 6 of this file; "the ticket's completion
criteria" = the plan's success criteria.

## 0. Size check

If the change has no behavior change and fits in one obvious edit (a typo, a doc sentence, a
single config value), say so, make the edit, and ask before committing. Run the pipeline for
everything else.

## 1. Preflight

- `codex` is on PATH. `agy` is needed only for the optional `gemini-4-carbon` third opinion in
  section 5; before declaring it unavailable, ask the user to run `! agy models`.
- The repo's own preflight scripts, when present (above). Report `BLOCKED` lines and stop.
- The astra medium plan-review command was checked by a live run on 2026-12-02: stderr showed
  `model: gpt-6.2-astra`, `sandbox: read-only`, `reasoning effort: medium`. Re-check it the same way
  after changing the command.

## 2. Intake

- The request source is the user's message plus anything it links (Slack, Confluence, a file).
- Pick a slug: lowercase `[a-z0-9-]`, at most 40 characters. Every path below uses it, so pick another
  when `ls /tmp/task-<slug>-*` finds files from an earlier request.
- Verify the premise against the code on `origin/<default branch>` with `git grep -n`. If it does
  not hold, report that and stop.
- If the request leaves a decision open that changes the result materially, ask the user now.

## 3. Plan and plan review

1. Collect the code, specs, tests, and immediate callers. Write `~/.claude/plans/task-<slug>.md`:
   the request verbatim, observable success criteria, and the plan.
2. Write `/tmp/task-<slug>-plan-review-prompt.md`, beginning with **"review-only; do not modify code
   or generate patches"**, followed by the plan.
3. Precheck `test ! -e /tmp/task-<slug>-plan-review-r<n>.md` as its own call. Then run with
   `run_in_background: true`, wait for its exit, and confirm with `test -s` on the same path:

   ```bash
   codex exec -m gpt-6.2-astra -c model_reasoning_effort=medium -c model_verbosity=high --strict-config -s read-only -o /tmp/task-<slug>-plan-review-r<n>.md - < /tmp/task-<slug>-plan-review-prompt.md
   ```

   Never `-p <profile>`: a mistyped profile falls back to the base config, which is
   `danger-full-access`, with exit 0.

4. Accept findings selectively; update the plan.

## 4. Implement

- Delegate with `Agent(subagent_type: "general-purpose", model: "opus")` and **no `name`
  parameter** (a named agent becomes a teammate whose report may not return). The prompt is a frozen
  spec: the plan, success criteria, verification commands, and the repo rules that apply.
- Branch from the freshly fetched default branch, with the repo's prefix convention. If the main
  checkout is dirty, use a separate worktree.
- Re-verify yourself afterwards with the repo's test, build, and type-check commands. Fresh output
  is the only evidence.

## 5. Code review: sol on the commit

`<base>` is `origin/<default branch>`, never the local branch. Sol's BLOCKING findings go in
`/tmp/task-<slug>-review-ledger.md`: round as `sol-r<n>@<sha7>`, `file:line` and gist, verdict
(`유효`, `오탐`, `범위 밖`), and the disproving command → observation or the fix SHA. Verify each
finding yourself with a command. `범위 밖` applies only when the defect already exists on `<base>`, fixing it is not in the
success criteria, and this diff neither copies it nor reaches it by a new path.

**Limitation check, every sol run.** Read the result for what the reviewer could not do ("could not
read", "could not run", a cut-off diff). Could not read the change = incomplete run. Could not run
a check = run that check yourself before passing. An incomplete run retries once on the next `<n>`;
a second failure is a Hold.

1. Check the repo's Definition of Done, then commit.
   - **Complexity review, once per change, before the sol gate**, when
     `~/.claude/skills/anti-slop/scripts/run-headless.sh` exists. Sol asks whether the diff is
     correct; `anti-slop` asks whether it met the request with more complexity than it needed. It runs
     here, after the commit because it reads only committed history and before sol so that sol reviews
     any simplification. Skip it when `/tmp/task-<slug>-anti-slop.json` already exists: an earlier pass
     started it, whatever its outcome, as when a CI fix in section 7 comes back through this section.
     Otherwise write the plan's success criteria and the request to `/tmp/task-<slug>-requirements.md`
     and run with `run_in_background: true`:

     ```bash
     bash ~/.claude/skills/anti-slop/scripts/run-headless.sh <base> HEAD /tmp/task-<slug>-requirements.md /tmp/task-<slug>-anti-slop.json
     ```

     Exit 0 = reviewed (record a non-zero denied-call count as a limitation) or no diff; 1 = incomplete,
     including a run stopped after 20 minutes; 3 = something wrote to the review worktree, this
     checkout, or shared git state during a read-only review: Hold, without pushing. Otherwise it is not a gate: an incomplete run, a `판단 보류` verdict, or a declined finding is
     recorded, never a Hold, and the limitation check and fail-twice rule above and below cover sol
     only. For each verified finding, simplify (re-run the section 4 verification and commit again)
     or record why not. Its findings stay out of the review ledger, whose rows count toward the
     three-round Hold.
2. **Final review: Codex sol, on the commit.** Precheck `test ! -e /tmp/task-<slug>-review-r<n>.md`,
   then run with `run_in_background: true`:

   ```bash
   codex exec review --base <base> -m gpt-6.2-sol -c 'review_model="gpt-6.2-sol"' -c model_reasoning_effort=high -c model_verbosity=high -c 'sandbox_mode="read-only"' -o /tmp/task-<slug>-review-r<n>.md
   ```

   `codex exec review` rejects `-s`, `-C`, and `-p` (exit 2); `cd` first instead of `-C`. Confirm
   with `test -s` after the task's exit. Sol gets the diff only, never the ledger.
3. Fix every `유효` sol finding, commit, and re-run sol on the new commit. At most two re-review
   rounds. Reviews pass when sol completed on the final commit, and no `유효` BLOCKING finding is open.
4. Hold when: a `유효` finding remains after two sol re-reviews; one finding class is BLOCKING in
   three rounds; a finding cannot be settled by evidence (one `gemini-4-carbon` third opinion is
   allowed first, per `tools.md`); or sol fails twice in a row.

## 6. Hold

Stop and report to the user: the decision needed, the options, a recommendation with its reason,
the progress so far, the branch, and the review ledger. Do not push and do not open a PR — unless
section 7 already opened one: then leave it open, and say in the report why it is not mergeable.
Then end the run.

## 7. PR and CI

1. Take the diff size from `git diff --stat <base>...HEAD`.
2. Push from the worktree that holds the branch. Open the PR with the repo's own PR skill when it
   has one (lxp_services: `create-pr`), otherwise `gh pr create` or `bb pr create` by remote.
   Title per repo convention; a ticket key from another tracker named in the request goes at the
   start of the description. The body explains why, states that the plan review and the sol
   review passed, includes the ledger when it has rows, and carries the complexity review's verdict
   with each verified finding's simplifying commit or reason for declining (or one line saying it was
   skipped or incomplete).
3. Wait for CI on the PR's current commit. On failure, read the log first: an infrastructure
   failure gets one re-run; a failure that also exists on `<base>` and that this diff does not
   reach is a Hold; anything else is fixed here, and a fix that is not pure formatting goes back
   through section 5.
4. Report: what changed and why, verification evidence, the plan-review and sol results, the complexity-review
   verdict, CI result, PR link, remaining work.

## Execution boundaries

Invoking this skill pre-authorizes: local edits, tests, builds, and lint; creating, committing, and
pushing a feature branch; opening a PR; delegating implementation to Opus and reviews to Codex
(and the optional carbon third opinion to agy); running the `anti-slop` complexity review in a headless `claude -p` session.

Still prohibited: commit or push to the default branch; merging a PR; deploying; running a shared
DB migration; rebase, force-push, or history rewrite; changes outside the request's scope (report
them, or record them with the repo's backlog tool when it has one).
