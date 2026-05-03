from __future__ import annotations

import json
import secrets
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def init_db(database_path: str) -> None:
    Path(database_path).parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(database_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS saved_diffs (
                id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL,
                config_json TEXT NOT NULL
            )
            """
        )


def save_diff_config(database_path: str, config: dict[str, Any]) -> str:
    init_db(database_path)
    created_at = datetime.now(timezone.utc).isoformat()
    config_json = json.dumps(config, ensure_ascii=False, sort_keys=True)

    with sqlite3.connect(database_path) as connection:
        for _ in range(12):
            diff_id = secrets.token_urlsafe(8)
            try:
                connection.execute(
                    "INSERT INTO saved_diffs (id, created_at, config_json) VALUES (?, ?, ?)",
                    (diff_id, created_at, config_json),
                )
                return diff_id
            except sqlite3.IntegrityError:
                continue

    raise RuntimeError("Could not allocate a saved diff id.")


def load_saved_diff(database_path: str, diff_id: str) -> dict[str, Any] | None:
    init_db(database_path)
    with sqlite3.connect(database_path) as connection:
        row = connection.execute(
            "SELECT config_json FROM saved_diffs WHERE id = ?",
            (diff_id,),
        ).fetchone()

    if row is None:
        return None
    return json.loads(row[0])

