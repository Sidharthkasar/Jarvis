"""
core/intent.py

Defines the structured Intent object that flows from the parser to the
router to a tool. Using a dataclass (instead of passing raw dicts
around) gives us type safety and a single place to see what fields an
intent can carry.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class IntentName(str, Enum):
    """Every intent JARVIS currently knows how to handle.

    Adding a new capability means adding a name here, a rule in
    command_parser.py, a tool function, and a route in router.py.
    """

    OPEN_APPLICATION = "open_application"
    OPEN_WEBSITE = "open_website"
    CREATE_FOLDER = "create_folder"
    OPEN_FOLDER = "open_folder"
    OPEN_FILE = "open_file"
    LIST_FILES = "list_files"
    TAKE_SCREENSHOT = "take_screenshot"
    SYSTEM_INFORMATION = "system_information"
    BATTERY_STATUS = "battery_status"
    CPU_USAGE = "cpu_usage"
    MEMORY_USAGE = "memory_usage"
    DISK_USAGE = "disk_usage"
    EXIT = "exit"
    HELP = "help"
    UNKNOWN = "unknown"


@dataclass
class Intent:
    """A structured, validated representation of what the user asked for.

    `name` selects which tool handles the request. `arguments` carries
    whatever that tool needs (e.g. an application name, a folder name).
    `raw_text` is kept for logging/debugging so we can always trace an
    intent back to exactly what the user typed.
    """

    name: IntentName
    arguments: dict = field(default_factory=dict)
    raw_text: str = ""
