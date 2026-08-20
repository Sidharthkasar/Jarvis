"""
config.py

Central configuration for JARVIS.

All configuration lives here so business logic never hardcodes paths,
flags, or secrets. Secrets are loaded from environment variables (via
.env) and are never committed to source control or logged.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# Load variables from a .env file in the project root, if present.
load_dotenv()

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
SCREENSHOTS_DIR = DATA_DIR / "screenshots"
LOGS_DIR = BASE_DIR / "logs"
MEMORY_FILE = DATA_DIR / "memory.json"

# Ensure runtime directories exist (safe to call every startup).
for directory in (DATA_DIR, SCREENSHOTS_DIR, LOGS_DIR):
    directory.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Application settings
# ---------------------------------------------------------------------------
APP_NAME = "JARVIS"
ASSISTANT_NAME = "JARVIS"

# ---------------------------------------------------------------------------
# Automation / security settings
# ---------------------------------------------------------------------------
# Mouse automation is high-risk (can click anything on screen), so it stays
# disabled until the user explicitly opts in via .env.
ENABLE_MOUSE_AUTOMATION = os.getenv("ENABLE_MOUSE_AUTOMATION", "false").lower() == "true"

# Keyboard automation is lower-risk but still gated, and restricted to a
# fixed allow-list of safe key combinations (see tools/keyboard.py).
ENABLE_KEYBOARD_AUTOMATION = os.getenv("ENABLE_KEYBOARD_AUTOMATION", "true").lower() == "true"

# Operations considered destructive/irreversible always require the user
# to type an explicit "yes" confirmation before executing.
REQUIRE_CONFIRMATION_FOR_DANGEROUS_ACTIONS = True

# Directories that file tools are allowed to touch. Anything outside these
# roots is rejected by the file tool, even if a command asks for it.
SAFE_DIRECTORIES = [
    Path.home() / "Desktop",
    Path.home() / "Downloads",
    Path.home() / "Documents",
    DATA_DIR,
]

# ---------------------------------------------------------------------------
# Voice settings (used starting Version 3 — not active in Phase 1)
# ---------------------------------------------------------------------------
VOICE_ENABLED = os.getenv("VOICE_ENABLED", "false").lower() == "true"

# ---------------------------------------------------------------------------
# AI settings (used starting Version 2 — not active in Phase 1)
# ---------------------------------------------------------------------------
AI_PROVIDER = os.getenv("AI_PROVIDER", "")  # e.g. "openai", "anthropic" — empty = disabled
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

# ---------------------------------------------------------------------------
# Logging settings
# ---------------------------------------------------------------------------
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = LOGS_DIR / "jarvis.log"
