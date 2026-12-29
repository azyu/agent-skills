#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo


SEOUL = ZoneInfo("Asia/Seoul")
TASK_PATTERN = re.compile(r"<task>(.*?)</task>", re.DOTALL)
REQUEST_MARKER_PATTERN = re.compile(
    r"(?:My request for Codex:|## My request for Codex:)(.*)$",
    re.DOTALL,
)
PATCH_FILE_PATTERN = re.compile(r"^\*\*\* (?:Add|Update|Delete) File: (.+)$", re.MULTILINE)
EDIT_TOOL_NAMES = {
    "apply_patch",
    "mcp__serena__create_text_file",
    "mcp__serena__replace_content",
    "mcp__serena__replace_symbol_body",
    "mcp__serena__insert_after_symbol",
    "mcp__serena__insert_before_symbol",
    "mcp__serena__rename_symbol",
}


@dataclass(slots=True)
class SessionSummary:
    session_id: str
    project_slug: str
    cwd: str
    thread_name: str
    task_summary: str
    local_date: str
    local_time: str
    commands: list[str]
    changed_files: list[str]
    analysis_only: bool


def normalize_whitespace(value: str) -> str:
    return " ".join(value.split())


def parse_timestamp(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def timestamp_from_filename(session_path: Path) -> str:
    match = re.search(r"rollout-(\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2})", session_path.name)
    if not match:
        return ""
    date_part, time_part = match.group(1).split("T", 1)
    return f"{date_part}T{time_part.replace('-', ':')}"


def project_slug_from_cwd(cwd: str) -> str:
    parts = Path(cwd).parts

    if ".claude" in parts:
        index = parts.index(".claude")
        if index > 0:
            return parts[index - 1]

    if ".codex" in parts and "worktrees" in parts:
        worktree_index = parts.index("worktrees")
        if worktree_index + 2 < len(parts):
            return parts[worktree_index + 2]

    return Path(cwd).name or "unknown-project"


def load_session_index(index_path: Path) -> dict[str, str]:
    if not index_path.exists():
        return {}

    thread_names: dict[str, str] = {}
    for line in index_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        entry = json.loads(line)
        session_id = entry.get("id")
        thread_name = entry.get("thread_name")
        if session_id and thread_name:
            thread_names[session_id] = thread_name
    return thread_names


def parse_function_arguments(raw_arguments: Any) -> dict[str, Any]:
    if isinstance(raw_arguments, dict):
        return raw_arguments
    if isinstance(raw_arguments, str) and raw_arguments.strip():
        try:
            parsed = json.loads(raw_arguments)
        except json.JSONDecodeError:
            return {}
        return parsed if isinstance(parsed, dict) else {}
    return {}


def extract_task_summary(user_messages: list[str], thread_name: str) -> str:
    for message in reversed(user_messages):
        request_match = REQUEST_MARKER_PATTERN.search(message)
        if request_match:
            return normalize_whitespace(request_match.group(1))

    for message in reversed(user_messages):
        matches = TASK_PATTERN.findall(message)
        if matches:
            return normalize_whitespace(matches[-1])

    for message in reversed(user_messages):
        trimmed = message.strip()
        if trimmed and "<INSTRUCTIONS>" not in trimmed and "<skill>" not in trimmed:
            if "</environment_context>" in trimmed:
                trimmed = trimmed.split("</environment_context>", 1)[1]
            return normalize_whitespace(trimmed)

    return thread_name


def extract_changed_files(tool_name: str, arguments: dict[str, Any]) -> list[str]:
    if tool_name == "apply_patch":
        patch = arguments.get("patch") or arguments.get("input") or ""
        if not isinstance(patch, str):
            return []
        return sorted({match.group(1) for match in PATCH_FILE_PATTERN.finditer(patch)})

    if tool_name == "mcp__serena__create_text_file":
        relative_path = arguments.get("relative_path")
        return [relative_path] if isinstance(relative_path, str) else []

    if tool_name in EDIT_TOOL_NAMES:
        relative_path = arguments.get("relative_path")
        return [relative_path] if isinstance(relative_path, str) else []

    return []


def parse_session_file(session_path: Path, session_index: dict[str, str]) -> SessionSummary:
    session_id = ""
    cwd = ""
    timestamp = ""
    user_messages: list[str] = []
    commands: list[str] = []
    changed_files: list[str] = []
    edit_seen = False

    for line in session_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue

        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue
        entry_type = entry.get("type")
        payload = entry.get("payload", {})

        if entry_type == "session_meta":
            timestamp = entry.get("timestamp", timestamp)
            session_id = payload.get("id", session_id)
            cwd = payload.get("cwd", cwd)
            timestamp = payload.get("timestamp", timestamp)
            continue

        if entry_type != "response_item":
            continue

        payload_type = payload.get("type")
        if payload_type == "message" and payload.get("role") == "user":
            for content in payload.get("content", []):
                text = content.get("text")
                if isinstance(text, str) and text.strip():
                    user_messages.append(text)
            continue

        if payload_type != "function_call":
            continue

        tool_name = payload.get("name", "")
        arguments = parse_function_arguments(payload.get("arguments"))

        command = arguments.get("cmd") or arguments.get("command")
        if isinstance(command, str) and command.strip():
            commands.append(command.strip())

        file_changes = extract_changed_files(tool_name, arguments)
        if file_changes:
            changed_files.extend(file_changes)
            edit_seen = True
        elif tool_name in EDIT_TOOL_NAMES:
            edit_seen = True

    timestamp = timestamp or timestamp_from_filename(session_path)
    local_dt = parse_timestamp(timestamp).astimezone(SEOUL)
    thread_name = session_index.get(session_id, session_path.stem)

    return SessionSummary(
        session_id=session_id,
        project_slug=project_slug_from_cwd(cwd),
        cwd=cwd,
        thread_name=thread_name,
        task_summary=extract_task_summary(user_messages, thread_name),
        local_date=local_dt.strftime("%Y-%m-%d"),
        local_time=local_dt.strftime("%H:%M"),
        commands=commands,
        changed_files=sorted(set(changed_files)),
        analysis_only=not edit_seen,
    )


def collect_session_paths(codex_home: Path) -> list[Path]:
    session_paths = list((codex_home / "sessions").rglob("rollout-*.jsonl"))
    archived_root = codex_home / "archived_sessions"
    if archived_root.exists():
        session_paths.extend(archived_root.glob("rollout-*.jsonl"))
    return sorted(session_paths)


def render_session_markdown(session: SessionSummary) -> str:
    lines = [
        f"## {session.local_time} — {session.session_id}",
        "",
        f"**프로젝트**: `{session.cwd}`",
        "",
        "### 요약",
        f"- 사용자가 `{session.task_summary}` 요청",
    ]

    if session.thread_name and session.thread_name != session.task_summary:
        lines.append(f"- 스레드 제목: `{session.thread_name}`")

    if session.analysis_only:
        lines.append("- 세션은 탐색/분석만 수행했고 실제 변경은 진행하지 않음")
    else:
        lines.append(f"- 변경 파일 {len(session.changed_files)}개 기록")

    lines.extend(["", "### 변경된 파일"])
    if session.changed_files:
        lines.extend(f"- `{path}`" for path in session.changed_files)
    else:
        lines.append("- 변경된 파일 없음")

    lines.extend(["", "### 주요 명령어"])
    if session.commands:
        lines.extend(f"- `{command}`" for command in session.commands)
    else:
        lines.append("- 없음")

    lines.extend(["", "----", ""])
    return "\n".join(lines)


def render_daily_markdown(project_slug: str, local_date: str, sessions: list[SessionSummary]) -> str:
    header = [
        f"# {project_slug} — {local_date}",
        "",
        f"- 세션 수: {len(sessions)}",
        "",
        "----",
        "",
    ]
    body = "".join(render_session_markdown(session) for session in sessions)
    return "\n".join(header) + body


def write_daily_summaries(
    sessions: list[SessionSummary],
    output_root: Path,
) -> list[Path]:
    grouped: dict[tuple[str, str], list[SessionSummary]] = defaultdict(list)
    for session in sessions:
        grouped[(session.project_slug, session.local_date)].append(session)

    written_paths: list[Path] = []
    for (project_slug, local_date), grouped_sessions in sorted(grouped.items()):
        grouped_sessions.sort(key=lambda item: (item.local_time, item.session_id))
        output_path = output_root / project_slug / f"{local_date}.md"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            render_daily_markdown(project_slug, local_date, grouped_sessions),
            encoding="utf-8",
        )
        written_paths.append(output_path)

    return written_paths


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate daily Markdown summaries from Codex session JSONL files."
    )
    parser.add_argument(
        "--codex-home",
        type=Path,
        default=Path.home() / ".codex",
        help="Path to the Codex home directory.",
    )
    parser.add_argument(
        "--output-root",
        type=Path,
        default=Path.home() / ".codex" / "summary",
        help="Directory where summary markdown files will be written.",
    )
    parser.add_argument(
        "--date",
        help="Only render sessions whose Asia/Seoul local date matches YYYY-MM-DD.",
    )
    parser.add_argument(
        "--project",
        help="Only render sessions for a specific normalized project slug.",
    )
    return parser


def main() -> int:
    parser = build_argument_parser()
    args = parser.parse_args()

    session_index = load_session_index(args.codex_home / "session_index.jsonl")
    sessions = [
        parse_session_file(path, session_index)
        for path in collect_session_paths(args.codex_home)
    ]

    if args.date:
        sessions = [session for session in sessions if session.local_date == args.date]
    if args.project:
        sessions = [session for session in sessions if session.project_slug == args.project]

    if not sessions:
        print("No matching sessions found.")
        return 0

    written_paths = write_daily_summaries(sessions, args.output_root)
    for path in written_paths:
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
