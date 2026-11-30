"""Per-user memory: sizes, taste, and what they kept or returned. The user owns it."""

from __future__ import annotations

import json
from pathlib import Path

from pydantic import BaseModel, Field


class UserMemory(BaseModel):
    user_id: str
    sizes: dict[str, str] = Field(default_factory=dict)  # e.g. {"shirt": "M slim"}
    budget_hint: float | None = None
    liked_brands: set[str] = Field(default_factory=set)
    returned_brands: set[str] = Field(default_factory=set)
    purchases: list[str] = Field(default_factory=list)  # product ids


class MemoryStore:
    """In-memory store with optional JSON file persistence. Swap for a database later."""

    def __init__(self, path: Path | None = None) -> None:
        self._path = path
        self._users: dict[str, UserMemory] = {}
        if path and path.exists():
            raw = json.loads(path.read_text())
            self._users = {uid: UserMemory.model_validate(m) for uid, m in raw.items()}

    def get(self, user_id: str) -> UserMemory:
        return self._users.setdefault(user_id, UserMemory(user_id=user_id))

    def save(self, memory: UserMemory) -> None:
        self._users[memory.user_id] = memory
        if self._path:
            data = {uid: m.model_dump(mode="json") for uid, m in self._users.items()}
            self._path.write_text(json.dumps(data, indent=2))
