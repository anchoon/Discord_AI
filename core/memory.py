import json
from pathlib import Path
from config import CONVERSATIONS_DIR, MAX_HISTORY


class ConversationMemory:
    def __init__(self, max_history: int = MAX_HISTORY):
        self.max_history = max_history

    def _get_file_path(self, channel_id: int) -> Path:
        return CONVERSATIONS_DIR / f"channel_{channel_id}.json"

    def load(self, channel_id: int) -> list[dict]:
        path = self._get_file_path(channel_id)
        if not path.exists():
            return []
        try:
            with path.open("r", encoding="utf-8") as f:
                data = json.load(f)
            return data[-self.max_history :]
        except Exception:
            return []

    def append(self, channel_id: int, role: str, content: str) -> None:
        history = self.load(channel_id)
        history.append({"role": role, "content": content})
        history = history[-self.max_history :]
        path = self._get_file_path(channel_id)
        with path.open("w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, indent=2)

    def clear(self, channel_id: int) -> None:
        path = self._get_file_path(channel_id)
        if path.exists():
            path.unlink()