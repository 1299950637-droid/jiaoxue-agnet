"""SQLite persistence and version management for generated course outlines."""

from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..core.config import get_settings


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class OutlineRepository:
    def __init__(self, db_path: Path | str | None = None):
        self.db_path = Path(db_path or get_settings().outline_db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS outlines (
                    id TEXT PRIMARY KEY,
                    course_name TEXT NOT NULL,
                    current_version INTEGER NOT NULL DEFAULT 1,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS outline_versions (
                    id TEXT PRIMARY KEY,
                    outline_id TEXT NOT NULL,
                    version INTEGER NOT NULL,
                    content_json TEXT NOT NULL,
                    change_note TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(outline_id) REFERENCES outlines(id) ON DELETE CASCADE,
                    UNIQUE(outline_id, version)
                );
                CREATE INDEX IF NOT EXISTS idx_outline_versions_outline
                ON outline_versions(outline_id, version DESC);
                """
            )

    def create(self, content: dict[str, Any], change_note: str = "首次生成") -> dict[str, Any]:
        outline_id = uuid.uuid4().hex
        timestamp = _now()
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO outlines(id, course_name, current_version, created_at, updated_at) VALUES (?, ?, 1, ?, ?)",
                (outline_id, content["course_name"], timestamp, timestamp),
            )
            connection.execute(
                "INSERT INTO outline_versions(id, outline_id, version, content_json, change_note, created_at) VALUES (?, ?, 1, ?, ?, ?)",
                (uuid.uuid4().hex, outline_id, json.dumps(content, ensure_ascii=False), change_note, timestamp),
            )
        return self.get(outline_id)

    def add_version(
        self, outline_id: str, content: dict[str, Any], change_note: str = "手动保存版本"
    ) -> dict[str, Any]:
        current = self.get(outline_id)
        version = current["version"] + 1
        timestamp = _now()
        with self._connect() as connection:
            connection.execute(
                "UPDATE outlines SET course_name=?, current_version=?, updated_at=? WHERE id=?",
                (content["course_name"], version, timestamp, outline_id),
            )
            connection.execute(
                "INSERT INTO outline_versions(id, outline_id, version, content_json, change_note, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (
                    uuid.uuid4().hex,
                    outline_id,
                    version,
                    json.dumps(content, ensure_ascii=False),
                    change_note,
                    timestamp,
                ),
            )
        return self.get(outline_id)

    def get(self, outline_id: str, version: int | None = None) -> dict[str, Any]:
        with self._connect() as connection:
            outline = connection.execute(
                "SELECT * FROM outlines WHERE id=?", (outline_id,)
            ).fetchone()
            if not outline:
                raise KeyError(outline_id)
            selected_version = version or outline["current_version"]
            row = connection.execute(
                "SELECT * FROM outline_versions WHERE outline_id=? AND version=?",
                (outline_id, selected_version),
            ).fetchone()
            if not row:
                raise KeyError(f"{outline_id}:v{selected_version}")
        return {
            **json.loads(row["content_json"]),
            "outline_id": outline_id,
            "version": row["version"],
            "change_note": row["change_note"],
            "created_at": outline["created_at"],
            "updated_at": outline["updated_at"],
            "version_created_at": row["created_at"],
        }

    def list(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT id, course_name, current_version, created_at, updated_at FROM outlines ORDER BY updated_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [
            {
                "outline_id": row["id"],
                "course_name": row["course_name"],
                "version": row["current_version"],
                "created_at": row["created_at"],
                "updated_at": row["updated_at"],
            }
            for row in rows
        ]

    def list_versions(self, outline_id: str) -> list[dict[str, Any]]:
        self.get(outline_id)
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT version, change_note, created_at FROM outline_versions WHERE outline_id=? ORDER BY version DESC",
                (outline_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    def reuse(self, outline_id: str, version: int | None = None) -> dict[str, Any]:
        source = self.get(outline_id, version)
        content = {
            key: value
            for key, value in source.items()
            if key not in {"outline_id", "version", "change_note", "created_at", "updated_at", "version_created_at"}
        }
        return self.create(content, change_note=f"复用 {outline_id} v{source['version']}")


_repository: OutlineRepository | None = None


def get_outline_repository() -> OutlineRepository:
    global _repository
    if _repository is None:
        _repository = OutlineRepository()
    return _repository
