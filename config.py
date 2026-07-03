"""Central configuration. All tunables and secrets load from .env."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# --- Secrets ---
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
GMAIL_ADDRESS = os.getenv("GMAIL_ADDRESS", "")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "")
RECIPIENT_EMAIL = os.getenv("RECIPIENT_EMAIL", GMAIL_ADDRESS)

# --- Model & cost controls ---
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-haiku-4-5-20251001")
MAX_SOURCES = int(os.getenv("MAX_SOURCES", "5"))          # sources fetched per lesson
MAX_CHARS_PER_SOURCE = 4000                               # cap text sent to the LLM (input tokens = cost)
ANALYSIS_MAX_TOKENS = 4000                                # verified key-points output
SCRIPT_MAX_TOKENS = 2500                                  # ~8-10 minute spoken script

# --- Audio ---
TTS_VOICE = os.getenv("TTS_VOICE", "en-US-AndrewNeural")  # free Microsoft neural voice

# --- Paths ---
BASE_DIR = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / "output"
PROGRESS_FILE = BASE_DIR / "progress.json"
OUTPUT_DIR.mkdir(exist_ok=True)


def validate() -> list[str]:
    """Return a list of missing required settings (empty = all good)."""
    missing = []
    if not ANTHROPIC_API_KEY:
        missing.append("ANTHROPIC_API_KEY")
    if not GMAIL_ADDRESS:
        missing.append("GMAIL_ADDRESS")
    if not GMAIL_APP_PASSWORD:
        missing.append("GMAIL_APP_PASSWORD")
    return missing
