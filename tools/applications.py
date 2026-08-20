"""
tools/applications.py

Handles opening desktop applications through a configurable registry
instead of hardcoding launch logic inline. Application paths differ
between Windows installations (e.g. VS Code may or may not be on PATH),
so each entry lists several ways to try, in order.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from dataclasses import dataclass

from utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class AppEntry:
    """One launchable application.

    `commands` is an ordered list of command strings to attempt. The
    first one found on PATH (or that runs successfully) wins. This lets
    us handle e.g. VS Code being invoked as "code" on most systems but
    missing entirely on others.
    """

    display_name: str
    commands: list[str]


# The application registry. Add new apps here — no other code changes
# needed for a simple PATH-launchable executable.
APPLICATION_REGISTRY: dict[str, AppEntry] = {
    "notepad": AppEntry("Notepad", ["notepad.exe", "notepad"]),
    "calculator": AppEntry("Calculator", ["calc.exe", "calc"]),
    "paint": AppEntry("Paint", ["mspaint.exe", "mspaint"]),
    "command prompt": AppEntry("Command Prompt", ["cmd.exe"]),
    "cmd": AppEntry("Command Prompt", ["cmd.exe"]),
    "powershell": AppEntry("PowerShell", ["powershell.exe", "powershell"]),
    "vscode": AppEntry("VS Code", ["code.cmd", "code"]),
    "vs code": AppEntry("VS Code", ["code.cmd", "code"]),
    "visual studio code": AppEntry("VS Code", ["code.cmd", "code"]),
}


def open_application(application: str) -> tuple[bool, str]:
    """Attempt to open a registered application.

    Returns (success, message). Never raises — launch failures are
    reported back as a normal result so the assistant can respond
    gracefully instead of crashing.
    """
    entry = APPLICATION_REGISTRY.get(application.lower())
    if entry is None:
        logger.warning("Application not in registry: %s", application)
        return False, f"I don't know how to open '{application}' yet."

    if sys.platform != "win32":
        # We're not on Windows (e.g. running tests on Linux/macOS) — don't
        # attempt to launch a real process, just report clearly.
        logger.info("Skipping actual launch of %s (non-Windows platform)", entry.display_name)
        return False, f"{entry.display_name} can only be launched on Windows."

    for command in entry.commands:
        executable = command.split(" ")[0]
        if shutil.which(executable) is None:
            continue
        try:
            subprocess.Popen(command, shell=False)  # noqa: S603 — fixed, registry-defined command
            logger.info("Opened application: %s (%s)", entry.display_name, command)
            return True, f"Opening {entry.display_name}."
        except OSError as exc:
            logger.error("Failed to launch %s via %r: %s", entry.display_name, command, exc)
            continue

    logger.warning("Could not find %s on this system.", entry.display_name)
    return False, f"I couldn't find {entry.display_name} on this system."
