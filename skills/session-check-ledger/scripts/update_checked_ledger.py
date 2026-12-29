#!/usr/bin/env python3

from __future__ import annotations

import argparse
import datetime as dt
import re
from pathlib import Path


TABLE_HEADERS = [
    "checked_at",
    "session_date",
    "session_id",
    "file",
    "status",
    "note",
]

SECTION_START = "## Checked Sessions"
SECTION_END = "## 운영 메모"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create or update a _checked.md ledger for raw session markdown files."
    )
    parser.add_argument("session_files", nargs="+", help="Raw session markdown files to record.")
    parser.add_argument("--target-dir", help="Raw sessions directory that should contain _checked.md.")
    parser.add_argument("--status", required=True, help="Ledger status value, e.g. reviewed.")
    parser.add_argument("--note", required=True, help="Short note for the ledger row.")
    parser.add_argument(
        "--checked-at",
        default=dt.date.today().isoformat(),
        help="Date to record in checked_at, default: today in local time.",
    )
    return parser.parse_args()


def read_frontmatter(session_file: Path) -> dict[str, str]:
    lines = session_file.read_text(encoding="utf-8").splitlines()
    if len(lines) < 3 or lines[0].strip() != "---":
        raise ValueError(f"{session_file} does not start with YAML frontmatter")

    data: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if ":" not in line:
            continue
        key, raw_value = line.split(":", 1)
        value = raw_value.strip().strip('"').strip("'")
        data[key.strip()] = value
    return data


def derive_row(session_file: Path, checked_at: str, status: str, note: str) -> dict[str, str]:
    meta = read_frontmatter(session_file)
    session_id = meta.get("session_id")
    session_date = meta.get("date")
    if not session_id or not session_date:
        raise ValueError(f"{session_file} is missing required frontmatter fields")

    return {
        "checked_at": checked_at,
        "session_date": session_date,
        "session_id": session_id,
        "file": session_file.name,
        "status": status,
        "note": note,
    }


def escape_cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ").strip()


def normalize_cell(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value.startswith("`") and value.endswith("`"):
        return value[1:-1].strip()
    return value


def format_row(row: dict[str, str]) -> str:
    rendered: list[str] = []
    for key in TABLE_HEADERS:
        value = row[key]
        if key in {"session_id", "file", "status"}:
            value = f"`{value}`"
        rendered.append(escape_cell(value))
    return "| " + " | ".join(rendered) + " |"


def default_ledger_text() -> str:
    return """# Session Check Ledger

마지막 업데이트: {updated_at}
대상: `Raw/sessions`
목적: 이미 검토한 세션을 다시 열어보지 않기 위한 최소 기록

## 상태 의미

| 상태 | 의미 |
| --- | --- |
| `priority` | 분석 우선순위까지 확인함 |
| `reviewed` | 세션 내용/메타를 확인하고 판단 메모를 남김 |
| `canonicalized` | legacy 파일명이나 중복 상태를 정리함 |

## Checked Sessions

| checked_at | session_date | session_id | file | status | note |
| --- | --- | --- | --- | --- | --- |

## 운영 메모

- 새로 확인한 세션만 한 줄 추가한다.
- 전수 목록으로 키우지 않는다.
- 세션 파일 frontmatter는 그대로 두고, 검토 이력은 이 파일에서만 관리한다.
"""


def ensure_ledger(ledger_path: Path) -> str:
    if ledger_path.exists():
        return ledger_path.read_text(encoding="utf-8")
    return default_ledger_text().format(updated_at=dt.date.today().isoformat())


def split_sections(text: str) -> tuple[str, list[str], str]:
    if SECTION_START not in text or SECTION_END not in text:
        raise ValueError(f"Ledger is missing required sections: {SECTION_START}, {SECTION_END}")

    before, rest = text.split(SECTION_START, 1)
    table_block, after = rest.split(SECTION_END, 1)
    table_lines = [line for line in table_block.strip("\n").splitlines()]
    return before, table_lines, after


def parse_existing_rows(table_lines: list[str]) -> dict[str, dict[str, str]]:
    rows: dict[str, dict[str, str]] = {}
    for line in table_lines:
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        if stripped.startswith("| checked_at "):
            continue
        if re.fullmatch(r"\|[\s:\-|]+\|", stripped):
            continue
        cells = [
            normalize_cell(cell.strip().replace("\\|", "|"))
            for cell in re.split(r"(?<!\\)\|", stripped.strip("|"))
        ]
        if len(cells) != len(TABLE_HEADERS):
            continue
        row = dict(zip(TABLE_HEADERS, cells))
        rows[row["session_id"]] = row
    return rows


def render_table(rows: dict[str, dict[str, str]]) -> str:
    ordered = sorted(
        rows.values(),
        key=lambda row: (row["session_date"], row["session_id"], row["file"]),
        reverse=True,
    )
    lines = [
        "| checked_at | session_date | session_id | file | status | note |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    lines.extend(format_row(row) for row in ordered)
    return "\n".join(lines)


def update_last_updated(text: str, updated_at: str, target_dir: Path) -> str:
    relative_target = f"Raw/sessions/{target_dir.name}"
    text = re.sub(
        r"^마지막 업데이트: .*?$",
        f"마지막 업데이트: {updated_at}",
        text,
        flags=re.MULTILINE,
    )
    text = re.sub(
        r"^대상: `.*?`$",
        f"대상: `{relative_target}`",
        text,
        flags=re.MULTILINE,
    )
    return text


def write_ledger(ledger_path: Path, rows: dict[str, dict[str, str]], checked_at: str, target_dir: Path) -> None:
    original = ensure_ledger(ledger_path)
    original = update_last_updated(original, checked_at, target_dir)
    before, _, after = split_sections(original)
    table = render_table(rows)
    content = f"{before}{SECTION_START}\n\n{table}\n\n{SECTION_END}{after}"
    ledger_path.write_text(content, encoding="utf-8")


def main() -> int:
    args = parse_args()
    session_files = [Path(path).expanduser().resolve() for path in args.session_files]
    target_dir = Path(args.target_dir).expanduser().resolve() if args.target_dir else session_files[0].parent
    ledger_path = target_dir / "_checked.md"

    original = ensure_ledger(ledger_path)
    _, table_lines, _ = split_sections(update_last_updated(original, args.checked_at, target_dir))
    rows = parse_existing_rows(table_lines)

    for session_file in session_files:
        if session_file.parent != target_dir:
            raise ValueError(f"{session_file} is not inside target dir {target_dir}")
        row = derive_row(session_file, args.checked_at, args.status, args.note)
        rows[row["session_id"]] = row

    write_ledger(ledger_path, rows, args.checked_at, target_dir)
    print(str(ledger_path))
    print(f"updated_rows={len(session_files)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
