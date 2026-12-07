---
name: blast-radius
description: "Audit what a change could break outside the diff before merging, look beyond grep for hidden interactions, and prove the key safety fact by running real code. Use for 'blast radius', 'what could this break', or reviewing a small diff that feels risky."
---

# Blast Radius

Find what a change breaks somewhere else before it ships. Listing direct callers is not the job; finding breakage that symbol grep will miss is.

## Confidence ladder

For every safety-critical fact, push it as far down this ladder as is cheap, and state explicitly where it stopped:

1. **Claimed** — stated from memory or intuition (insufficient on its own).
2. **Cited** — pointed to exact `file:line` or pinned dependency source.
3. **Traced** — walked the concrete execution/render/failure path step by step.
4. **Executed** — ran a script or test calling the real code that fails loudly if wrong.
5. **Reproduced live** — verified inside the running app/scene under realistic state.

Never present step 1–3 as proof when step 4–5 is needed to trust the change.

## Steps

1. **Read the full change and history.** Inspect the diff, changed symbols, behavioral deltas, and any prior failed attempts. If 2+ prior fixes sharing one premise failed the same gate, write down that premise and challenge it directly before trusting another tweak.
2. **Identify the one fact safety depends on.** Most risky-looking small diffs hinge on one or two core invariants (e.g., "no sibling layer sits at z >= 0 over this node", "this cache entry is already unreachable"). Focus here instead of listing vague maybes.
3. **Look beyond grep.** Check what symbol search misses:
   - Shared prefabs/scenes/configs reused by unrelated callers (e.g., player vs boss/UI layers).
   - Execution order and lifecycle: initialization, teardown, async/microtasks, signal order, render/z-index/y-sort hierarchy.
   - Implicit contracts: JSON/wire formats, DB columns, serialized resources, feature flags, dependency internals, callers 2–3 hops downstream.
4. **Assess risks honestly.** Separate confirmed risks from checked-and-cleared items. For every risk, cite real `file:line`, explain the exact failure mechanism, and rate likelihood and impact. Never invent callers or APIs.
5. **Prove the key fact by running code.** Run a targeted script, unit check, or real-scene reproduction against the actual code and record the exact output. If the current environment is read-only or lacks the runtime, explicitly mark the fact **unproven** (stating the highest ladder step reached) and provide the exact minimal command/repro required before merge.

## Output format

- **What it does**: Concrete behavioral change, including effects not obvious from the diff alone.
- **The one fact it's safe because of**: State the invariant, the confidence ladder step reached (1–5), and the proof output — or mark **unproven** if not executed.
- **Risks**: Per risk — failure mechanism, `file:line`, likelihood & impact, and verification step (include proof if reproduced).
- **Cleared**: Paths checked and why they are safe.
- **Before you merge**: The cheapest concrete check, script, or live repro that catches the real failure (and whether to block merge until run).
