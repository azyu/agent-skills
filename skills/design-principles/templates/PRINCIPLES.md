# Design Principles

Durable tradeoff rules in priority order. When two confirmed rules conflict, the earlier one wins. Humans approve additions, promotions from `## Draft`, and deletions. Never reuse retired `DP-<n>` IDs.

## DP-1: <Short imperative name>

- **Rule:** When <X> conflicts with <Y>, choose <X>.
- **Gives up:** <concrete cost knowingly accepted>
- **Exception:** <when the rule yields, or none known>
- **Evidence:** <file path, commit, PR, or explicit user decision>

## Always ask me first

- <decision type that always requires human approval>

## Draft

<!-- Inferred or unconfirmed rules live here. Do NOT cite Draft rules as settled authority. Move above only after explicit user confirmation. -->

- **Candidate:** <short name> — <rule / gives up / source>

## Changes

- YYYY-MM-DD — Initial set confirmed with <name>.
