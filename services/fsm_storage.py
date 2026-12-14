from __future__ import annotations

import json
from typing import Any

from aiogram.fsm.state import State
from aiogram.fsm.storage.base import BaseStorage, StateType, StorageKey

from database import Database


class SqliteFSMStorage(BaseStorage):
    """Persistent SQLite-backed FSM storage so Telegram bot dialogs survive restarts."""

    def __init__(self, db: Database) -> None:
        self._db = db

    @staticmethod
    def _make_key(key: StorageKey) -> str:
        parts = [
            str(key.bot_id),
            str(key.chat_id),
            str(key.user_id),
            str(key.thread_id or ""),
            str(key.business_connection_id or ""),
            str(key.destiny or "default"),
        ]
        return ":".join(parts)

    async def set_state(self, key: StorageKey, state: StateType = None) -> None:
        resolved = state.state if isinstance(state, State) else state
        await self._db.set_fsm_state(self._make_key(key), resolved)

    async def get_state(self, key: StorageKey) -> str | None:
        return await self._db.get_fsm_state(self._make_key(key))

    async def set_data(self, key: StorageKey, data: dict[str, Any]) -> None:
        payload = json.dumps(data or {}, ensure_ascii=False, default=str)
        await self._db.set_fsm_data(self._make_key(key), payload)

    async def get_data(self, key: StorageKey) -> dict[str, Any]:
        raw = await self._db.get_fsm_data(self._make_key(key))
        if not raw:
            return {}
        try:
            parsed = json.loads(raw)
            return parsed if isinstance(parsed, dict) else {}
        except Exception:
            return {}

    async def close(self) -> None:
        return None
