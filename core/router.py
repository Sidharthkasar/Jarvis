"""
core/router.py

Receives a parsed Intent and dispatches it to the one approved tool
function registered for it. This is the enforcement point described in
the project's safety architecture:

    USER COMMAND -> INTENT DETECTION -> VALIDATION -> APPROVED TOOL -> ACTION

Only intents present in TOOL_REGISTRY can ever execute. There is no
fallback path that runs arbitrary text as a command.
"""

from __future__ import annotations

from typing import Callable

from core.intent import Intent, IntentName
from security.permissions import is_dangerous
from tools import applications, browser, files, screenshots, system
from utils.logger import get_logger

logger = get_logger(__name__)

# Every entry is a callable that takes an Intent and returns (success, message).
# Adding a capability means adding one line here plus the underlying tool
# function — nothing else in the router changes.
TOOL_REGISTRY: dict[IntentName, Callable[[Intent], tuple[bool, str]]] = {
    IntentName.OPEN_APPLICATION: lambda i: applications.open_application(i.arguments["application"]),
    IntentName.OPEN_WEBSITE: lambda i: browser.open_website(i.arguments["site"], i.arguments.get("url")),
    IntentName.CREATE_FOLDER: lambda i: files.create_folder(i.arguments["name"], i.arguments.get("location")),
    IntentName.OPEN_FOLDER: lambda i: files.open_folder(i.arguments["location"]),
    IntentName.LIST_FILES: lambda i: files.list_files(i.arguments["location"]),
    IntentName.OPEN_FILE: lambda i: files.open_file(i.arguments["path"]),
    IntentName.TAKE_SCREENSHOT: lambda i: screenshots.take_screenshot(),
    IntentName.SYSTEM_INFORMATION: lambda i: system.get_system_information(),
    IntentName.BATTERY_STATUS: lambda i: system.get_battery_status(),
    IntentName.CPU_USAGE: lambda i: system.get_cpu_usage(),
    IntentName.MEMORY_USAGE: lambda i: system.get_memory_usage(),
    IntentName.DISK_USAGE: lambda i: system.get_disk_usage(),
}


def route(intent: Intent, confirm_callback: Callable[[str], bool] | None = None) -> tuple[bool, str]:
    """Dispatch an intent to its registered tool.

    `confirm_callback` is called for dangerous intents to get explicit
    user approval before execution. It receives a description and
    returns True/False. If omitted, dangerous intents are refused by
    default rather than silently executed.
    """
    handler = TOOL_REGISTRY.get(intent.name)

    if handler is None:
        logger.info("No handler registered for intent: %s", intent.name)
        return False, "I don't know how to perform that action yet."

    if is_dangerous(intent.name.value):
        if confirm_callback is None or not confirm_callback(intent.raw_text):
            logger.info("Dangerous intent declined or not confirmed: %s", intent.name)
            return False, "Action cancelled — not confirmed."

    try:
        success, message = handler(intent)
    except KeyError as exc:
        logger.error("Missing expected argument for intent %s: %s", intent.name, exc)
        return False, "I didn't get enough information to do that."
    except Exception as exc:
        logger.exception("Unhandled error executing intent %s: %s", intent.name, exc)
        return False, "Something went wrong while doing that."

    logger.info("Tool result for %s: success=%s", intent.name, success)
    return success, message
