# Project Goals

Ordering = priority when goals conflict. Humans approve project-level target changes. Delete retired or met goals (git keeps history) and never reuse retired `G-<n>` IDs.

## Project goals

### G-1: <Outcome>

- **Metric:** <signal, unit, counting rule incl. failures/timeouts>
- **Baseline:** <value (YYYY-MM-DD, commit) | UNMEASURED>
- **Target:** <threshold by YYYY-MM-DD or milestone>
- **Guardrail:** <metric and limit that must not worsen>
- **Method:** <exact command, query, dataset, and run conditions>
- **Kill criteria:** <optional — stoppable bets/experiments only; omit for evergreen goals>

## Subsystem goals

<!-- Optional. Tag each with the parent goal it serves. -->

### SUB-1 (↑G-1): <Outcome>

- **Metric:** ...
- **Baseline:** ...
- **Target:** ...
- **Guardrail:** ...
- **Method:** ...
