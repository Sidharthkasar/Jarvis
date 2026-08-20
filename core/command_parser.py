"""
core/command_parser.py

Converts raw user text into a structured Intent.

Version 1 uses deterministic rule-based matching on purpose — no LLM,
no fuzzy matching magic. This keeps behavior 100% predictable and easy
to debug while the rest of the architecture (router, tools, security)
gets proven out. Version 2 (see ai/llm.py) will eventually replace or
augment this with an LLM that outputs the same Intent shape.
"""

from __future__ import annotations

import re

from core.intent import Intent, IntentName
from utils.logger import get_logger

logger = get_logger(__name__)

# Known websites the user can refer to by short name. Extend this dict to
# teach JARVIS new sites without touching parsing logic.
KNOWN_WEBSITES = {
    "google": "https://www.google.com",
    "youtube": "https://www.youtube.com",
    "github": "https://www.github.com",
    "gmail": "https://mail.google.com",
    "chatgpt": "https://chat.openai.com",
    "claude": "https://claude.ai",
}

# Known application keys. The actual executable/path resolution happens in
# tools/applications.py — the parser only needs to recognize the name.
KNOWN_APPLICATIONS = {
    "notepad",
    "calculator",
    "paint",
    "command prompt",
    "cmd",
    "powershell",
    "vscode",
    "vs code",
    "visual studio code",
}

# Known safe folder shortcuts -> resolved in tools/files.py
KNOWN_FOLDER_LOCATIONS = {"desktop", "downloads", "documents"}


def _strip_politeness(text: str) -> str:
    """Remove filler words like 'please' / 'could you' that don't affect intent."""
    text = re.sub(r"\b(please|could you|can you|jarvis|hey jarvis)\b", "", text, flags=re.I)
    return text.strip()


def parse_command(raw_text: str) -> Intent:
    """Parse raw user input into a structured Intent.

    Matching is intentionally simple and ordered from most to least
    specific. Returns IntentName.UNKNOWN if nothing matches, rather than
    raising — an unrecognized command should never crash JARVIS.
    """
    original = raw_text
    text = _strip_politeness(raw_text.lower())

    if not text:
        return Intent(name=IntentName.UNKNOWN, raw_text=original)

    # --- Exit -------------------------------------------------------
    if text in {"exit", "quit", "shutdown jarvis", "goodbye"}:
        return Intent(name=IntentName.EXIT, raw_text=original)

    # --- Help ---------------------------------------------------------
    if text in {"help", "what can you do", "commands"}:
        return Intent(name=IntentName.HELP, raw_text=original)

    # --- System information -------------------------------------------
    if "system information" in text or "system info" == text:
        return Intent(name=IntentName.SYSTEM_INFORMATION, raw_text=original)
    if "battery" in text:
        return Intent(name=IntentName.BATTERY_STATUS, raw_text=original)
    if "cpu" in text:
        return Intent(name=IntentName.CPU_USAGE, raw_text=original)
    if "memory usage" in text or "ram usage" in text:
        return Intent(name=IntentName.MEMORY_USAGE, raw_text=original)
    if "disk usage" in text or "storage usage" in text:
        return Intent(name=IntentName.DISK_USAGE, raw_text=original)

    # --- Screenshot -----------------------------------------------------
    if "screenshot" in text:
        return Intent(name=IntentName.TAKE_SCREENSHOT, raw_text=original)

    # --- Website ----------------------------------------------------
    website_match = re.search(r"open website (\w+)", text)
    if website_match:
        site = website_match.group(1)
        return Intent(
            name=IntentName.OPEN_WEBSITE,
            arguments={"site": site, "url": KNOWN_WEBSITES.get(site)},
            raw_text=original,
        )
    # "open youtube" / "open google" shorthand — only if the word is a
    # known site, so it doesn't collide with "open application" below.
    open_match = re.search(r"^open (\w+)$", text)
    if open_match and open_match.group(1) in KNOWN_WEBSITES:
        site = open_match.group(1)
        return Intent(
            name=IntentName.OPEN_WEBSITE,
            arguments={"site": site, "url": KNOWN_WEBSITES[site]},
            raw_text=original,
        )

    # --- Folder operations --------------------------------------------
    create_folder_match = re.search(
        r"create folder (?:called )?(.+?)(?: (?:on|in) (?:my )?(\w+))?$", text
    )
    if text.startswith("create folder") and create_folder_match:
        name = create_folder_match.group(1).strip()
        location = create_folder_match.group(2)
        return Intent(
            name=IntentName.CREATE_FOLDER,
            arguments={"name": name, "location": location},
            raw_text=original,
        )

    open_folder_match = re.search(r"open folder (\w+)", text)
    if open_folder_match:
        return Intent(
            name=IntentName.OPEN_FOLDER,
            arguments={"location": open_folder_match.group(1)},
            raw_text=original,
        )

    list_files_match = re.search(r"list files(?: in)? (\w+)", text)
    if list_files_match:
        return Intent(
            name=IntentName.LIST_FILES,
            arguments={"location": list_files_match.group(1)},
            raw_text=original,
        )

    open_file_match = re.search(r"open file (.+)", text)
    if open_file_match:
        return Intent(
            name=IntentName.OPEN_FILE,
            arguments={"path": open_file_match.group(1).strip()},
            raw_text=original,
        )

    # --- Application (checked after website/folder to avoid false hits) -
    app_match = re.search(r"open (.+)", text)
    if app_match:
        app_name = app_match.group(1).strip()
        if app_name in KNOWN_APPLICATIONS:
            return Intent(
                name=IntentName.OPEN_APPLICATION,
                arguments={"application": app_name},
                raw_text=original,
            )
        # Not a known app or site — fall through to unknown so the tool
        # layer doesn't get asked to guess at arbitrary executables.

    logger.info("No rule matched for input: %r", original)
    return Intent(name=IntentName.UNKNOWN, raw_text=original)
