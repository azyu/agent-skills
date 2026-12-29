# README patterns

Choose the row that matches the reader's goal. Each link points to the relevant lines of a README reviewed on 2026-12-28. These examples inform structure. Use the target repository for facts and commands.

| Reader's goal | What the reference shows | How to adapt it |
|---|---|---|
| Search files | [BurntSushi/ripgrep](https://github.com/BurntSushi/ripgrep/blob/ec5b085980a704c78b66e2bee88bd943c51db6c7/README.md?plain=1#L1-L9) explains default exclusions in the opening. | Mention a surprising default before it causes a misleading result. |
| Use an interactive CLI | [junegunn/fzf](https://github.com/junegunn/fzf/blob/f344eab223f217f3ab2bad8005c4eedb19a96634/README.md?plain=1#L283-L328) connects piped input, selection keys, and output. | Show what to pass in, what to press, and what comes back. |
| Complete a workflow | [astral-sh/uv](https://github.com/astral-sh/uv/blob/6fb60d87fb39b3e0e83f1083058817d4584d3c11/README.md?plain=1#L85-L118) follows one project through several commands. | Reuse one example from setup to a meaningful check. Link other workflows separately. |
| Evaluate a library | [psf/requests](https://github.com/psf/requests/blob/514c1623fefff760bfa15a693aa38e474aba8560/README.md?plain=1#L9-L38) shows a call and the response before installation. | Put a tiny input and observable return value near the top. Include the import. |
| Handle invalid input | [colinhacks/zod](https://github.com/colinhacks/zod/blob/6cfead2a7ade64b09ec28921208b971c8dade6c1/README.md?plain=1#L104-L137) follows a successful parse with error handling. | Reuse the same example for failure when recovery is part of the API contract. |
| Build an API | [fastapi/fastapi](https://github.com/fastapi/fastapi/blob/ac33e813011cc67d5cc11e2d674e3b5e1c932013/README.md?plain=1#L145-L255) connects a named file, launch command, request, and response. | Show how to exercise the running app and recognize a correct response. |
| Choose a package | [vitejs/vite](https://github.com/vitejs/vite/blob/d17d739eedc4e8ede5973f1533826f27554c2078/README.md?plain=1#L34-L50) links the guide and maps packages to their directories. | At a monorepo root, route readers by task. Put setup details in the relevant package README. |
| Use or embed an app | [excalidraw/excalidraw](https://github.com/excalidraw/excalidraw/blob/30a4c631a5e4ffc1c1f9dab6a54b6dca495bc676/README.md?plain=1#L53-L95) separates hosted features from package integration. | Label the hosted app, integration, and contributor paths so readers can pick one. |
| Trust an app with data | [immich-app/immich](https://github.com/immich-app/immich/blob/5d55ba16f98f7ce8cbc9431d05f37cc557ed4eb9/README.md?plain=1#L52-L73) puts backup advice before installation and demo links. | Place material data risks before the affected action. Offer a demo when one exists. |
| Run a service locally | [n8n-io/n8n](https://github.com/n8n-io/n8n/blob/bf42c73adc9fc15ae1df77b2932fba70a222d830/README.md?plain=1#L18-L33) pairs the runtime requirement and storage setup with the editor URL. | Name what persists and how to reach the running service. Keep production deployment separate. |

## Worked opening for a CLI

````markdown
# ripgrep

Search files or piped text for lines that match a pattern.

## Find warnings in a log

Download the [release archive](https://github.com/BurntSushi/ripgrep/releases) for your platform.
Extract `rg` into a directory on your `PATH`. In a POSIX shell, filter two log entries.

```sh
printf 'INFO ready\nWARN disk full\n' | rg '^WARN '
```

Only the warning appears.

```text
WARN disk full
```
````
