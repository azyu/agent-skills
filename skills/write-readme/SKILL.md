---
name: write-readme
description: Outline, write, review, or improve a project or package README (리드미) from repository files or supplied project details.
---

# Write README

Help a new reader decide whether the project fits and get one useful result.

## Establish the facts

- Identify the intended reader and their first task. Respect the requested scope. For an outline or review, respond in chat. For a focused edit, preserve unrelated sections, anchors, and generated blocks.
- If the workspace is unavailable or read-only, use the files or details provided and return the requested draft or edits in your reply.
- Honor repository instructions and templates. For a GitHub landing page, check for an existing README in `.github/`, the root, then `docs/`, in that order. Default to root `README.md` for a new project. Keep package-specific edits local.
- Use the requested language, then the project's documentation language, then the request's language. Keep commands, identifiers, and actual output intact.
- Check entry points, manifests, examples, tests, and release evidence as needed. A package name in a manifest alone does not establish that readers can install it from a registry. Distinguish a released version from the checkout.
- For an empty or planned project, describe the confirmed purpose and current status. Skip unavailable steps. Ask only if a missing fact prevents a useful draft.

## Shape the page

For a new README or a substantial rewrite, choose the closest example in [README patterns](references/patterns.md) relative to this skill's directory. If the reference is unavailable, use the outline below. Adapt it to the reader. Replace every placeholder and drop sections that add no useful information.

````markdown
# {{Project name}}

{{What the reader can accomplish with this project, in one sentence.}}

## Quick start

{{Prerequisites, starting directory, and any warning needed before the first action.}}

```sh
{{Shortest supported setup and first use with concrete input}}
```

{{What success looks like, such as an output line, a file, or a visible change.}}

## {{Next task or help}}

{{One useful variation or a direct link to the relevant guide.}}
````

- Lead with a small input and result when that explains the project faster than a feature list. For a hosted app, a working link and a first action can replace the shell block.
- Use highlights only for distinct tasks that help readers choose. Substantiate performance claims with measurements and conditions.
- Give one recommended path. Label alternatives by audience or platform. Keep contributor setup separate from end-user installation. Link to maintained guides for longer workflows.
- Add a badge only for a verifiable signal. Use an existing screenshot or short demo when it explains an interaction, with descriptive alt text or a text alternative. Include license and contribution links only when supported by the project.

## Check the result

Follow the instructions from the stated starting point. Run safe local examples when feasible and compare the actual result with the text. Keep prompts and output outside copyable commands. Use safe sample inputs and never include real credentials.

Prefer relative links within the repository. Check paths from the README's directory, heading anchors, image paths, and code fences. Preserve required notices. In the handoff, distinguish what ran from what was checked against source and flag any remaining uncertainty.
