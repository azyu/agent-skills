# Visual and interaction evidence

For a design concept, still-only or interaction review, compare a current product screen or approved reference with the candidate when available. Choose one representative object and action, align equivalent viewport sizes and states side by side, and assess hierarchy, legibility, material, stable identity and return where visible. If a discrepancy is observed, identify its location and impact; after an authorized change, retest that same state. Report missing evidence only when it limits a conclusion. Orbit is optional.

For an authorized real interaction review, choose one representative flow and record the environment, device or simulator, OS, build, display and accessibility settings, data, and starting state. Capture screenshots of the initial and final states, plus a continuous recording covering opening, reversal or cancellation, return, rapid repeated taps and an interruption such as background/foreground or a system sheet. Repeat under relevant accessibility settings and layout sizes where feasible. Do not substitute an animated mockup or screenshots for actual interaction.

Inspect the recording at normal speed, then frame by frame around each transition, reversal and interruption. For example, with ffmpeg and an already verified absolute task scratch directory, preserve every source frame from seconds 2 up to 3. Set `TASK_DIR` and `INPUT` to absolute paths; verify storage identity and capacity as required by the environment before running:

```sh
(
  case "$TASK_DIR" in /*) ;; *) exit 1 ;; esac
  case "$INPUT" in /*) ;; *) exit 1 ;; esac
  parent=$(cd "$TASK_DIR" && pwd -P) || exit 1
  out=$(mktemp -d "$parent/frames.XXXXXXXX") || exit 1
  resolved=$(cd "$out" && pwd -P) || exit 1
  case "$resolved" in "$parent"/frames.*) ;; *) exit 1 ;; esac
  parent_dev=$(stat -f %d "$parent") || exit 1
  out_dev=$(stat -f %d "$resolved") || exit 1
  [ "$parent_dev" = "$out_dev" ] || exit 1
  ffmpeg -n -copyts -i "$INPUT" -vf 'trim=start=2:end=3,showinfo' -fps_mode passthrough -start_number 0 "$resolved/frame-%04d.png" 2> "$resolved/frames.log"
)
```

In `frames.log`, `showinfo` output number `n` corresponds to `frame-NNNN.png`; `pts_time` records the original source timeline in seconds (check the input time origin). Inspect the actual frames alongside the recording, and preserve timestamps for findings.

Pass when controls remain identifiable and legible, content does not clip or overlap, navigation has a clear destination and return path, and transitions do not flash, jump, leave stale overlays or obscure essential content. Reversal and interruption must settle into a coherent state; repeated taps must not create duplicate actions or stacked presentations. Verify focus, selection and scroll context on return; test VoiceOver interaction and reduced-motion behavior directly when relevant. If a check was not performed, mark it unverified rather than passing it. Note that simulator observations do not establish physical-device responsiveness, and neither constitutes release evidence without the applicable release checks.
