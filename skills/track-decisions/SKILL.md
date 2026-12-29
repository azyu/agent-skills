---
name: track-decisions
description: Track design preferences, UX defaults, and technical choices left open during implementation. Use when the user asks for a running record of unspecified decisions and a final comparison of alternatives and tradeoffs.
---

# Track implementation decisions

Keep a running list for the current task. Report it in chat unless the user requests a file. If no implementation task is in scope, ask what to track.

## During implementation

Treat explicit requirements, confirmed setup answers, and binding project rules as settled. A recommendation the user has not accepted is still open.

Record each choice as it arises if a reasonable alternative would noticeably affect what the user sees, how the product behaves, or what it costs to maintain or change. Include visual preferences and interaction details. Skip mechanical edits and routine formatting.

- For a reversible choice within scope, proceed and note the choice, the relevant constraint, the alternatives considered, and what a later change would touch.
- Before a hard-to-reverse choice or a material change in direction, explain the impact, recommend an option, and wait for the user's decision. Continue independent work where possible.
- Update an entry if the choice changes. Distinguish choices the user confirmed during the work from defaults you selected. Do not promote a default to a permanent preference.

## At handoff

Check the list against the delivered result. Report the most consequential choices first, alongside the normal work summary. Default to Korean and address the user as 선생님.

| 결정과 적용 결과 | 선택 이유 | 검토한 대안과 장단점 | 변경 비용과 근거 |
|---|---|---|---|
| 기본값으로 최신 주문부터 표시 | 최근 주문을 바로 확인할 수 있음 | 오래된 주문부터 표시하면 대기 주문을 처리하기 쉬움. 최신 주문은 목록 아래에 표시됨 | 낮음 · 기본 정렬과 테스트만 변경 |

Use concrete consequences for each comparison. If no alternative was recorded, say so. Label any later suggestion as a new option. When joining mid-task, flag earlier choices inferred from artifacts and leave undocumented reasons unknown. If no material decisions arose, say so briefly and omit the table.
