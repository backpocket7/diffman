from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


class SourceReadError(ValueError):
    pass


@dataclass(frozen=True)
class SourceReadResult:
    text: str
    path: str
    byte_count: int
    replacement_characters: int


def read_source_path(path_value: str, max_bytes: int) -> SourceReadResult:
    if not path_value.strip():
        raise SourceReadError("Enter an absolute source path.")

    path = Path(path_value).expanduser()
    if not path.is_absolute():
        raise SourceReadError("Source path must be absolute.")

    try:
        stat = path.stat()
    except OSError as exc:
        raise SourceReadError(f"Cannot read source path: {exc.strerror or exc}") from exc

    if not path.is_file():
        raise SourceReadError("Source path must point to a regular file.")
    if stat.st_size > max_bytes:
        raise SourceReadError(f"Source file is larger than the {max_bytes} byte limit.")

    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise SourceReadError(f"Cannot read source file: {exc.strerror or exc}") from exc

    text = raw.decode("utf-8", errors="replace")
    return SourceReadResult(
        text=text,
        path=str(path),
        byte_count=len(raw),
        replacement_characters=text.count("\ufffd"),
    )

