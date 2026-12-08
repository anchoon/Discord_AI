import logging
import requests
from config import OLLAMA_BASE_URL, OLLAMA_MODEL

logger = logging.getLogger("discord_ai")


class OllamaClient:
    def __init__(self, base_url: str = OLLAMA_BASE_URL, model: str = OLLAMA_MODEL):
        self.base_url = base_url
        self.model = model

    def chat(self, messages: list[dict], temperature: float = 0.7) -> str:
        url = f"{self.base_url}/api/chat"
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
            },
        }
        try:
            resp = requests.post(url, json=payload, timeout=120)
            resp.raise_for_status()
            data = resp.json()
            return data.get("message", {}).get("content", "").strip()
        except requests.RequestException as e:
            logger.exception("Ollama API 요청 실패")
            return f"[Ollama 연결 오류] {e}"