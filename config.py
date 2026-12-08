import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN", "").strip()
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:7b").strip()

EXCHANGE_API_KEY = os.getenv("EXCHANGE_API_KEY", "").strip()
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY", "").strip()
MAX_HISTORY = int(os.getenv("MAX_HISTORY", "20"))

DATA_DIR = BASE_DIR / "data"
KNOWLEDGE_DIR = DATA_DIR / "knowledge"
CONVERSATIONS_DIR = DATA_DIR / "conversations"
UPLOADS_DIR = BASE_DIR / "uploads"
OUTPUTS_DIR = BASE_DIR / "outputs"
LOGS_DIR = BASE_DIR / "logs"

for folder in (KNOWLEDGE_DIR, CONVERSATIONS_DIR, UPLOADS_DIR, OUTPUTS_DIR, LOGS_DIR):
    folder.mkdir(parents=True, exist_ok=True)