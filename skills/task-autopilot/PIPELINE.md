# Autopilot Pipeline (P1–P7), generic fallback

Derived from lxp_services `.claude/skills/jira-autopilot/PIPELINE.md`; keep the P-stage headings identical (checked by scripts/check-pipeline-skeleton.sh).

Use this file only in a repo that does not ship `.claude/skills/jira-autopilot/PIPELINE.md`. It carries the stage order, the gate commands, and the tool-level rules, without the measured traps of that repo. The repo's `AGENTS.md` overrides the generic commands below. `<base>` is `origin/<default branch>`, never the local branch: a stale local branch widens the review diff with commits this PR did not make, and nothing signals it.

## Bindings and Hook Points

The entry (`SKILL.md` next to this file) fills these.

| Binding             | Meaning                                                                                            |
| ------------------- | -------------------------------------------------------------------------------------------------- |
| `<id>`              | The run's identifier; every `"$TMPDIR"/<id>-*` path below uses it.                                      |
| Requirements source | What the plan copies so it stands alone.                                                           |
| Success criteria    | What "done" means for P4's Definition of Done, the `범위 밖` conditions and the complexity review. |
| PR title key        | The tracker key the PR carries, if any.                                                            |
| Branch name         | The branch P2 creates.                                                                             |
| `범위 밖` action    | What happens to a finding or CI failure classified `범위 밖` (P5 step 3, P7 step 4).               |

| Hook           | Fires                                                                              | Core expects                                                                                        |
| -------------- | ---------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| `H-stage`      | Before each stage                                                                  | A progress record; a failure never blocks.                                                          |
| `H-plan`       | When the plan is written (P1 step 3)                                               | A plan summary outside the plan file.                                                               |
| `H-class`      | After each P5 review round                                                         | A mirror of the running class list.                                                                 |
| `H-escalation` | When a P5 step 4 escalation ends                                                   | The outcome recorded outside the session.                                                           |
| `H-hold`       | In P6                                                                              | The Hold record, the push rule for reasons other than the complexity review's exit 3, and the exit. |
| `H-pr`         | After P7 step 2 opens the PR, and after any re-entry that changes the final commit | Anything attached to the open PR. May be empty.                                                     |
| `H-done`       | P7 step 5                                                                          | The result record and the report.                                                                   |

## Model Routing by Stage

| Stage                                                 | Owner                                                                               | Invocation                                                         |
| ----------------------------------------------------- | ----------------------------------------------------------------------------------- | ------------------------------------------------------------------ |
| Plan review (P1)                                      | Codex `gpt-6.3-astra` / high effort                                                 | `codex exec ... -s read-only -o <file>` (P1 step 4)                |
| Implementation (P2)                                   | Opus subagent                                                                       | Anonymous `Agent(subagent_type: "general-purpose", model: "opus")` |
| Complexity review (P4, once per `<id>`, not a gate)   | Headless Claude Code running the user-scope `anti-slop` skill                       | `bash ~/.claude/skills/anti-slop/scripts/run-headless.sh ...`      |
| Adversarial review (P5)                               | Codex `gpt-6.3-astra` / medium effort                                               | `codex exec review --base <base> ...` (P5 step 2)                  |
| Architecture escalation (P5, recurring finding class) | Fable through the Claude Code advisor tool, and Codex `gpt-6.3-astra` / high effort | P5 step 4                                                          |
| Third opinion (P5 step 3, once)                       | `gemini-4-carbon`                                                                   | `agy`                                                              |
| Driving, verification, commits, PR                    | This session                                                                        | Direct execution                                                   |

The table and commands give defaults. Read the local `Model routing` table in `~/.claude/rules/tools.md`. For each specified role, substitute the local Codex model and effort in the command, including both `-m` and `review_model` for P5. Pass the model, effort, verbosity and sandbox explicitly. Use the same host-approved `TMPDIR` for every round.

## P1 Plan

1. Collect the code, specs, tests, and immediate callers relevant to the requirements source. Search with `git grep -n <pat>`.
2. When the work involves heavy analysis of design forks or tradeoffs, ask the advisor for advice on the draft plan. Advice does not replace the plan review.
3. Write the plan under `~/.claude/plans/` with a copy of the requirements source, the success criteria, and the plan. Then run `H-plan`.
4. Write `"$TMPDIR"/<id>-plan-review-prompt.md`, beginning with **"review-only; do not modify code or generate patches"**, followed by the plan. Follow "Shared Execution Rules for Review Gates" (P5). One statement per Bash call.

   ```bash
   test ! -e "$TMPDIR"/<id>-plan-review-r<n>.md
   ```

   ```bash
   codex exec -m gpt-6.3-astra -c model_reasoning_effort=high -c model_verbosity=high --strict-config -s read-only -o "$TMPDIR"/<id>-plan-review-r<n>.md - < "$TMPDIR"/<id>-plan-review-prompt.md
   ```

   ```bash
   test -s "$TMPDIR"/<id>-plan-review-r<n>.md
   ```

5. Accept findings selectively; update the plan.

## P2 Implement

- Delegate with `Agent(subagent_type: "general-purpose", model: "opus")` and **no `name` parameter** (a named agent becomes a teammate whose report may not return). The prompt is a frozen spec: the plan, success criteria, verification commands, and the repo rules that apply.
- Branch from the freshly fetched default branch, with the branch name binding. If the main checkout is dirty, use a separate worktree. Push from the worktree that holds the branch.

## P3 Verify

Re-verify yourself afterwards. One rule: every changed path gets a check that can fail on it. A path inside a project with test, build, and type-check commands gets all three that it has — a test run does not necessarily type-check test files, and a build does not compile them. Any other path gets whichever check covers it (its own tests, a shell syntax check, the Markdown formatter). A diff that mixes both runs both. Record which check covered which paths. Fresh output is the only evidence.

## P4 Commit and complexity review

1. Check the repo's Definition of Done, then commit.
   - **Complexity review, once per `<id>`, before P5**, when `~/.claude/skills/anti-slop/scripts/run-headless.sh` exists. P5 asks whether the diff is correct; `anti-slop` asks whether it met the success criteria with more complexity than they needed. It runs after the commit because it reads only committed history, and before P5 so that P5 reviews any simplification. Skip it when `"$TMPDIR"/<id>-anti-slop.json` already exists: an earlier pass started it, whatever its outcome, as when a P5 step 4 restructure or a P7 step 4 CI fix comes back through this stage. Otherwise write the success criteria and the requirements source to `"$TMPDIR"/<id>-requirements.md` and run with `run_in_background: true`:

     ```bash
     bash ~/.claude/skills/anti-slop/scripts/run-headless.sh <base> HEAD "$TMPDIR"/<id>-requirements.md "$TMPDIR"/<id>-anti-slop.json
     ```

     Exit 0 = reviewed (record a non-zero denied-call count as a limitation) or no diff; 1 = incomplete, including a run stopped after 20 minutes; 3 = something wrote to the review worktree, this checkout, or shared git state during a read-only review: Hold under P6 without pushing. Otherwise it is not a gate: an incomplete run, a `판단 보류` verdict, or a declined finding is recorded, never a Hold. For each verified finding, simplify (re-run P3 and commit again) or record why not. Its findings stay out of the P5 review ledger.

## P5 Review gate

1. Start from the commit P4 made. P5 is entered through P4 (from P3, after a P5 step 4 restructure, after a P7 step 4 CI fix). Every round reviews committed history, so commit a fix before its re-review.
2. **Codex code review, on the commit.** One statement per Bash call; `cd` to the worktree first when you work in one.

   ```bash
   test ! -e "$TMPDIR"/<id>-review-r<n>.md
   ```

   ```bash
   codex exec review --base <base> -m gpt-6.3-astra -c 'review_model="gpt-6.3-astra"' -c model_reasoning_effort=medium -c model_verbosity=high -c 'sandbox_mode="read-only"' -o "$TMPDIR"/<id>-review-r<n>.md
   ```

   ```bash
   test -s "$TMPDIR"/<id>-review-r<n>.md
   ```

   The reviewer gets the diff only, never the ledger.

3. Verify each BLOCKING finding yourself with a command, fix every `유효` finding, commit, and re-run the review on the new commit. **At most two re-reviews.** Reviews pass when the review completed on the final commit, no `유효` BLOCKING finding is open, and step 4's trigger has not fired — or its escalation dismissed that class, which then continues as step 4 says. A class in its third BLOCKING round escalates even when that round's finding was judged `오탐`.
   - Keep `"$TMPDIR"/<id>-review-ledger.md`: round as `r<n>@<sha7>`, `file:line` and gist, verdict (`유효`, `오탐`, `범위 밖`), and the disproving command → observation or the fix SHA.
   - `범위 밖` applies only when the defect already exists on `<base>`, fixing it is not in the success criteria, and this diff neither copies it nor gives it a new call path or input. Then apply the entry's `범위 밖` action.
   - A finding evidence cannot settle, where you and the reviewer disagree: one `gemini-4-carbon` third opinion through `agy` is allowed, once, before the Hold. Its opinion alone never satisfies the step 4 dismissal conditions.
4. **When one finding class has produced a BLOCKING finding in three or more rounds, stop fixing instances and escalate.** "Same class" means a shared root cause or the same kind of fix each time. Keep the class list in the plan file and run `H-class` after each round. Write one brief: the design, the recurring class round by round, what was tried, and the question **is this control at the right layer, or is the recurrence structural — or is the finding itself invalid?**
   - Launch Codex first, with `run_in_background: true`, under the shared rules:

     ```bash
     codex exec -m gpt-6.3-astra -c model_reasoning_effort=high -c model_verbosity=high --strict-config -s read-only -o "$TMPDIR"/<id>-arch-r<n>.md - < <absolute brief file path>
     ```

   - Then call the advisor tool (Fable) on the brief before reading Codex's result, so neither sees the other's answer. Do not use an `Agent` model override for Fable.
   - Synthesize, breaking ties on evidence from the repo. Outcomes: restructure, then re-enter P4; dismiss the class, only when both reviewers independently judge the finding invalid and a record that predates this work (a requirements decision, a spec, a decision record, or a verified fact about the code on `<base>`) says so; or Hold under P6 with the synthesis attached. Record the outcome through `H-escalation`, and in the PR body when one is open. The restructured diff gets two re-reviews of its own; the class list carries across, so the same class recurring after a restructure is a Hold, not a second escalation. A dismissal clears that class only; every other BLOCKING finding still goes through step 3. Once none remains, continue with the committed diff unchanged: to P7 step 1 when no PR is open, or, when a P7 step 4 CI fix brought the run back, push the final commit to the open PR's branch, update its body, and return to P7 step 4's CI check on that commit. A dismissal covers that one class only, and only while its record holds: a later P5 round that raises the class again first rechecks the record against the new commit, and a finding the record no longer covers is BLOCKING again.
5. If a review gate cannot run because of infrastructure, Hold under P6. Do not open a PR without review gates.

### Shared Execution Rules for Review Gates (P1 Plan Review · P5 Step 2 Adversarial Review · P5 Step 4 Architecture Escalation)

The two subcommands do not take the same options:

| Flag               | `codex exec`                | `codex exec review` | Use instead                             |
| ------------------ | --------------------------- | ------------------- | --------------------------------------- |
| `-s` / `--sandbox` | accepted                    | rejected, exit 2    | `-c 'sandbox_mode="read-only"'`         |
| `-C` / `--cd`      | accepted                    | rejected, exit 2    | a standalone `cd <dir>` before the call |
| `-p` / `--profile` | accepted but forbidden here | rejected, exit 2    | `-m` and `-c` on every invocation       |

- Never `-p <profile>`: a mistyped profile falls back to the base config with exit 0.
- Run Codex in the foreground of a Bash call with `run_in_background: true`, so its death returns a task notification; never through a child agent or shell `&`. Only that call is backgrounded; the precheck and the confirmation are ordinary calls.
- A task-start acknowledgement is not completion. Wait for the task's exit code before the confirmation.
- Use a fresh per-round result path (`r1` → `r2` → …), assert it does not exist before the run, and pass only on exit 0 plus `test -s`. A bare `test` prints nothing; judge it by exit status. Retry an incomplete run once on the next `r<n>`; a second failure is a Hold under P6. The ledger is the one file reused across rounds.
- Read the result for what the reviewer could not do ("could not read", "could not run", a cut-off diff). Could not read the material the review needs = incomplete run. Could not run a check (P5 step 2 only) = run that check yourself on the reviewed commit before passing; a failing substitute is a BLOCKING finding, and one that cannot run here is a Hold.

## P6 Hold

Hold when: two or more approaches materially change the result and the requirements record no decision; a `유효` finding remains after two re-reviews and the escalation did not end in a restructure or a dismissal; a finding evidence cannot settle after the third opinion; a policy or product decision is needed; verification is unavailable; the scope proves to be at least twice the stated scope; a review gate cannot run; or the complexity review exits 3.

1. Record through `H-hold` the decision needed, the options, the recommendation and its reason, the progress so far, the branch, and the review ledger. After the complexity review's exit 3, the record also carries `git rev-parse HEAD`, `git status --short` and the script's stderr.
2. After the complexity review's exit 3, never push. For any other reason, `H-hold` decides whether to push.
3. Do not open a PR — unless P7 already opened one: leave it open and say why it is not mergeable.
4. End the run.

## P7 PR and CI

1. Take the diff size from `git diff --stat <base>...HEAD`.
2. Push from the worktree that holds the branch. Open the PR with the repo's own PR skill when it has one, otherwise `gh pr create` or `bb pr create` by remote. Title per repo convention; place the PR title key as the entry says. The body explains why, states that the plan review and the code review passed, includes the ledger when it has rows and any P5 step 4 outcome with the record a dismissal rests on, and carries the complexity review's verdict with each verified finding's simplifying commit or reason for declining (or one line saying it was skipped or incomplete).
3. Run `H-pr` (it may be empty).
4. Wait for CI on the PR's current commit. On failure, read the log first: an infrastructure failure gets one re-run, and an infrastructure failure on the re-run is a Hold under P6 (verification unavailable); a failure that meets the `범위 밖` conditions of P5 step 3 (fixing it is not in the success criteria, it fails on `<base>` too, and this diff neither copies it nor gives it a new call path or input) is handled by the entry's `범위 밖` action; anything else is fixed here. A fix that is not pure formatting goes back through P4 and P5 first. Then push to the same PR, update its body with the new ledger rows (edit the step 2 body; never open a second PR), run step 3 again, and judge completion on the final commit's CI run.
5. Once the CI result on the final commit is in, run `H-done`, leading with any P5 step 4 dismissal.
