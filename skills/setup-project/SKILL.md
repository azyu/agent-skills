---
name: setup-project
description: Interview the user about first-time project setup (프로젝트 초기 설정). Use when they want guided questions to start a new project or run an existing repository for the first time. Skip routine feature work and troubleshooting.
---

# Project setup interview

Find the shortest path to the user's first working result. Keep the interview read-only. Only change files, install dependencies, or run setup if the user also requested that work.

## Start with what is known

Use the conversation and any project brief first. If the target is unclear, ask whether this is a new project or an existing repo. Do not assume a home or tool configuration directory is the target.

For an existing repo, get the path if needed. Inspect relevant instructions, README, manifests, lockfiles, example configuration, and CI. Resolve conflicts from evidence where possible. If a service needs credentials, ask whether access is available. Never read secret files or request secret values.

## Ask one question at a time

Ask the most consequential unanswered question, then **wait for the reply**. Default to Korean and address the user as 선생님. Use the user's own examples. Skip decisions already settled by the user or repo.

- **New project** — Start with the first useful outcome. “선생님, 첫 버전에서 누가 어떤 일을 할 수 있어야 하나요? 예를 들면 ‘제가 카드 내역 CSV를 넣으면 월별 지출 합계가 보여요’처럼요.”
- **Existing repo** — Identify what needs to work first. If both modes are documented, ask “선생님, 오늘은 샘플 데이터로 화면만 확인해도 될까요? 화면 확인이 목적이라면 이 방법이 가장 빠릅니다. 실제 연동을 확인하려면 로컬 API도 필요합니다.”

Choose each follow-up from the last answer. Ask only what changes the first setup. Consider the target device, required stack or team conventions, data storage, external services, and build or test requirements. Leave hosting and collaboration for later unless they matter now.

For example, after the CSV answer, ask “선생님, 앱을 다시 열 때 이전 내역이 남아 있어야 하나요?” If the user only needs a one-time calculation, skip storage, account, and sync questions.

When there are real alternatives, give a recommendation and the practical tradeoff. If the user says “추천해줘”, carry the simplest suitable option forward as a proposal. For “미정”, record what depends on it and move on.

## Finish in chat

Stop when you can describe the first run and its success check, or when the user asks to wrap up. Separate confirmed decisions from recommendations and open blockers. Give an ordered setup checklist and one concrete check with its expected result. Distinguish proposed commands from commands actually tested.
