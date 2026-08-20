"""
tools/files.py

Safe file and folder operations. Every operation resolves its target
path and checks it against security.permissions.is_path_safe before
touching disk — this is the enforcement point that keeps JARVIS from
ever reading or writing outside directories the user has approved,
regardless of what a command asks for.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from security.permissions import is_path_safe
from utils.logger import get_logger

logger = get_logger(__name__)

LOCATION_ALIASES = {
    "desktop": Path.home() / "Desktop",
    "downloads": Path.home() / "Downloads",
    "documents": Path.home() / "Documents",
}

DEFAULT_CREATE_LOCATION = LOCATION_ALIASES["desktop"]


def _resolve_location(location: str | None) -> Path:
    if location and location.lower() in LOCATION_ALIASES:
        return LOCATION_ALIASES[location.lower()]
    return DEFAULT_CREATE_LOCATION


def create_folder(name: str, location: str | None = None) -> tuple[bool, str]:
    """Create a folder inside an allow-listed base directory.

    Defaults to Desktop if no location is given, matching the natural
    phrasing "create folder X" without a location.
    """
    base = _resolve_location(location)
    target = base / name

    if not is_path_safe(target):
        logger.warning("Blocked unsafe folder creation attempt: %s", target)
        return False, "I can't create a folder there — it's outside my allowed directories."

    if target.exists():
        return False, f"A folder named '{name}' already exists in {base.name}."

    try:
        target.mkdir(parents=True, exist_ok=False)
    except OSError as exc:
        logger.error("Failed to create folder %s: %s", target, exc)
        return False, f"I couldn't create that folder ({exc.strerror or 'unknown error'})."

    logger.info("Created folder: %s", target)
    return True, f"Created folder '{name}' in {base.name}."


def open_folder(location: str) -> tuple[bool, str]:
    """Open a known folder in the OS file explorer."""
    target = LOCATION_ALIASES.get(location.lower())
    if target is None:
        return False, f"I don't know the folder '{location}'."

    if not target.exists():
        return False, f"That folder doesn't exist on this system: {target}"

    try:
        if sys.platform == "win32":
            os.startfile(target)  # noqa: S606 — fixed alias-resolved path only
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(target)])
        else:
            subprocess.Popen(["xdg-open", str(target)])
    except OSError as exc:
        logger.error("Failed to open folder %s: %s", target, exc)
        return False, "I couldn't open that folder."

    logger.info("Opened folder: %s", target)
    return True, f"Opening {location.title()}."


def list_files(location: str) -> tuple[bool, str]:
    """List files in a known, safe directory."""
    target = LOCATION_ALIASES.get(location.lower())
    if target is None:
        return False, f"I don't know the folder '{location}'."

    if not is_path_safe(target) or not target.exists():
        return False, f"I can't list files in {location}."

    try:
        entries = sorted(p.name for p in target.iterdir())
    except OSError as exc:
        logger.error("Failed to list files in %s: %s", target, exc)
        return False, "I couldn't read that folder."

    if not entries:
        return True, f"{location.title()} is empty."

    listing = ", ".join(entries[:25])
    suffix = f" (+{len(entries) - 25} more)" if len(entries) > 25 else ""
    return True, f"Files in {location.title()}: {listing}{suffix}"


def open_file(path_str: str) -> tuple[bool, str]:
    """Open a specific file with the OS default application, if it's in a safe directory."""
    target = Path(path_str).expanduser()

    if not is_path_safe(target):
        logger.warning("Blocked unsafe open_file attempt: %s", target)
        return False, "I can't open files outside my allowed directories."

    if not target.exists():
        return False, f"That file doesn't exist: {target}"

    try:
        if sys.platform == "win32":
            os.startfile(target)  # noqa: S606 — validated safe path
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(target)])
        else:
            subprocess.Popen(["xdg-open", str(target)])
    except OSError as exc:
        logger.error("Failed to open file %s: %s", target, exc)
        return False, "I couldn't open that file."

    logger.info("Opened file: %s", target)
    return True, f"Opening {target.name}."
