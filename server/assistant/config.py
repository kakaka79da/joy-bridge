"""설정 로더 — 모든 값과 비밀은 .env 에서만 읽는다. 코드에 하드코딩 금지."""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _req(key: str) -> str:
    v = os.getenv(key, "").strip()
    if not v:
        raise RuntimeError(f"환경변수 {key} 가 비어 있습니다. .env 를 확인하거나 install.sh 를 다시 실행하세요.")
    return v


def _int(key: str, default: int) -> int:
    try:
        return int(os.getenv(key, "").strip() or default)
    except ValueError:
        return default


def _bool(key: str, default: bool) -> bool:
    return os.getenv(key, str(default)).strip().lower() in ("1", "true", "yes", "on")


# ── 텔레그램 ──────────────────────────────────────────────────────────────────
TELEGRAM_BOT_TOKEN = _req("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = _req("TELEGRAM_CHAT_ID")

# ── AI (분류·요약·답장 작성) ──────────────────────────────────────────────────
#   gemini : Google AI Studio 키 사용 (기본)
#   openai : OpenAI 호환 API — OpenAI, Ollama(로컬), LM Studio, vLLM 등
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini").strip().lower()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-flash-lite-latest").strip()
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1").strip().rstrip("/")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "qwen3:4b").strip()

# ── 메일 ─────────────────────────────────────────────────────────────────────
ENABLE_OUTLOOK = _bool("ENABLE_OUTLOOK", False)        # Microsoft 365 (OAuth)
MS_CLIENT_ID = os.getenv("MS_CLIENT_ID", "").strip()
MS_TENANT = os.getenv("MS_TENANT", "common").strip()
MS_TOKEN_CACHE = BASE_DIR / "secrets" / "ms_token_cache.json"

# ── 휴대폰 앱 수신 ────────────────────────────────────────────────────────────
INGEST_HOST = os.getenv("INGEST_HOST", "0.0.0.0").strip()
INGEST_PORT = _int("INGEST_PORT", 8077)
INGEST_TOKEN = os.getenv("INGEST_TOKEN", "").strip()

# ── 동작 ─────────────────────────────────────────────────────────────────────
POLL_INTERVAL_SEC = _int("POLL_INTERVAL_SEC", 300)
QUIET_START = _int("QUIET_START", 23)
QUIET_END = _int("QUIET_END", 7)
NEWS_DIGEST_HOURS = [int(h) for h in os.getenv("NEWS_DIGEST_HOURS", "9,18").split(",") if h.strip()]
TIMEZONE = os.getenv("TIMEZONE", "Asia/Seoul").strip()
REPLY_VIA = os.getenv("REPLY_VIA", "bot").strip().lower()     # bot | agent
if REPLY_VIA in ("hermes", "openclaw", "mcp"):
    REPLY_VIA = "agent"

# ── 경로 ─────────────────────────────────────────────────────────────────────
DB_PATH = BASE_DIR / "data" / "assistant.db"
VOICE_SAMPLE_PATH = BASE_DIR / "data" / "voice_samples.txt"

for p in (DB_PATH.parent, MS_TOKEN_CACHE.parent):
    p.mkdir(parents=True, exist_ok=True)
