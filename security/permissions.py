"""
security/permissions.py

Central safety gate for JARVIS.

This module answers exactly one question for the router: "does this
action need explicit user confirmation before it runs?" It does not
execute anything itself — tools remain responsible for their own logic.
Keeping this decision in one place means every dangerous action is
governed by the same rule, instead of each tool inventing its own.
"""

from __future__ import annotations

from pathlib import Path

from config import SAFE_DIRECTORIES

# Intents that are destructive or hard/impossible to undo. Anything in
# this set must be confirmed by the user (see core/router.py) before the
# matching tool is invoked.
DANGEROUS_INTENTS = {
    "delete_file",
    "delete_folder",
    "shutdown_system",
    "restart_system",
    "kill_process",
    "modify_system_settings",
    "install_software",
    "change_firewall_settings",
    "change_registry_settings",
}


def is_dangerous(intent_name: str) -> bool:
    """Return True if the given intent requires explicit confirmation."""
    return intent_name in DANGEROUS_INTENTS


def is_path_safe(path: Path) -> bool:
    """Check that a path is inside one of the configured safe directories.

    File tools use this before touching disk so a command can never read,
    write, or create outside directories the user has approved.
    """
    try:
        resolved = path.resolve()
    except OSError:
        return False

    for safe_dir in SAFE_DIRECTORIES:
        try:
            resolved.relative_to(safe_dir.resolve())
            return True
        except ValueError:
            continue
    return False
