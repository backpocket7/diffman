from __future__ import annotations

from dataclasses import dataclass
from difflib import SequenceMatcher
from html import escape


@dataclass(frozen=True)
class DiffRow:
    kind: str
    left_no: int | None
    right_no: int | None
    left_html: str
    right_html: str


@dataclass(frozen=True)
class DiffResult:
    rows: list[DiffRow]
    stats: dict[str, int]


def build_diff(left_text: str, right_text: str) -> DiffResult:
    left_lines = left_text.splitlines()
    right_lines = right_text.splitlines()
    matcher = SequenceMatcher(None, left_lines, right_lines, autojunk=False)

    rows: list[DiffRow] = []
    stats = {"equal": 0, "deleted": 0, "inserted": 0, "substituted": 0}

    for tag, left_start, left_end, right_start, right_end in matcher.get_opcodes():
        left_block = left_lines[left_start:left_end]
        right_block = right_lines[right_start:right_end]

        if tag == "equal":
            for offset, line in enumerate(left_block):
                rows.append(
                    DiffRow(
                        kind="equal",
                        left_no=left_start + offset + 1,
                        right_no=right_start + offset + 1,
                        left_html=escape(line),
                        right_html=escape(line),
                    )
                )
                stats["equal"] += 1
        elif tag == "delete":
            for offset, line in enumerate(left_block):
                rows.append(
                    DiffRow(
                        kind="delete",
                        left_no=left_start + offset + 1,
                        right_no=None,
                        left_html=escape(line),
                        right_html="",
                    )
                )
                stats["deleted"] += 1
        elif tag == "insert":
            for offset, line in enumerate(right_block):
                rows.append(
                    DiffRow(
                        kind="insert",
                        left_no=None,
                        right_no=right_start + offset + 1,
                        left_html="",
                        right_html=escape(line),
                    )
                )
                stats["inserted"] += 1
        elif tag == "replace":
            rows.extend(
                _replacement_rows(
                    left_block,
                    right_block,
                    left_start_line=left_start + 1,
                    right_start_line=right_start + 1,
                    stats=stats,
                )
            )

    return DiffResult(rows=rows, stats=stats)


def _replacement_rows(
    left_block: list[str],
    right_block: list[str],
    *,
    left_start_line: int,
    right_start_line: int,
    stats: dict[str, int],
) -> list[DiffRow]:
    rows: list[DiffRow] = []
    pair_count = min(len(left_block), len(right_block))

    for index in range(pair_count):
        left_html, right_html = _inline_diff(left_block[index], right_block[index])
        rows.append(
            DiffRow(
                kind="replace",
                left_no=left_start_line + index,
                right_no=right_start_line + index,
                left_html=left_html,
                right_html=right_html,
            )
        )
        stats["substituted"] += 1

    for index in range(pair_count, len(left_block)):
        rows.append(
            DiffRow(
                kind="delete",
                left_no=left_start_line + index,
                right_no=None,
                left_html=escape(left_block[index]),
                right_html="",
            )
        )
        stats["deleted"] += 1

    for index in range(pair_count, len(right_block)):
        rows.append(
            DiffRow(
                kind="insert",
                left_no=None,
                right_no=right_start_line + index,
                left_html="",
                right_html=escape(right_block[index]),
            )
        )
        stats["inserted"] += 1

    return rows


def _inline_diff(left_line: str, right_line: str) -> tuple[str, str]:
    matcher = SequenceMatcher(None, left_line, right_line, autojunk=False)
    left_parts: list[str] = []
    right_parts: list[str] = []

    for tag, left_start, left_end, right_start, right_end in matcher.get_opcodes():
        left_piece = escape(left_line[left_start:left_end])
        right_piece = escape(right_line[right_start:right_end])

        if tag == "equal":
            left_parts.append(left_piece)
            right_parts.append(right_piece)
        elif tag == "delete":
            left_parts.append(f'<span class="inline inline-del">{left_piece}</span>')
        elif tag == "insert":
            right_parts.append(f'<span class="inline inline-ins">{right_piece}</span>')
        elif tag == "replace":
            left_parts.append(f'<span class="inline inline-del">{left_piece}</span>')
            right_parts.append(f'<span class="inline inline-ins">{right_piece}</span>')

    return "".join(left_parts), "".join(right_parts)

