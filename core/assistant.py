"""
core/assistant.py

The JARVIS orchestrator. Owns the read-parse-route-respond loop and the
few responses that aren't tool-specific (unknown command, help, exit).
main.py just starts this — all the logic lives here so it stays testable
without a real terminal.
"""

from __future__ import annotations

from config import ASSISTANT_NAME
from core.command_parser import parse_command
from core.intent import IntentName
from core.router import route
from utils.logger import get_logger

logger = get_logger(__name__)

HELP_TEXT = (
    "I can currently help with:\n"
    "  open notepad / calculator / paint / command prompt / powershell / vscode\n"
    "  open website <google|youtube|github|gmail|...>\n"
    "  create folder <name> [on desktop|downloads|documents]\n"
    "  open folder <desktop|downloads|documents>\n"
    "  list files in <desktop|downloads|documents>\n"
    "  open file <path>\n"
    "  take screenshot\n"
    "  system information / battery status / cpu usage / memory usage / disk usage\n"
    "  exit"
)


def _console_confirm(raw_text: str) -> bool:
    """Ask the user to confirm a dangerous action via the console."""
    print(f"{ASSISTANT_NAME}: This action requires confirmation: \"{raw_text}\"")
    answer = input("Continue? (yes/no): ").strip().lower()
    return answer in {"yes", "y"}


def handle_input(text: str) -> tuple[str, bool]:
    """Process one line of user input.

    Returns (response_message, should_exit). Kept pure of any print/input
    side effects (aside from the confirmation prompt) so it's easy to
    unit test.
    """
    logger.info("User command: %s", text)
    intent = parse_command(text)
    logger.info("Parsed intent: %s (%s)", intent.name, intent.arguments)

    if intent.name == IntentName.EXIT:
        return "Shutting down. Goodbye.", True

    if intent.name == IntentName.HELP:
        return HELP_TEXT, False

    if intent.name == IntentName.UNKNOWN:
        return "I don't know how to perform that action yet. Type 'help' to see what I can do.", False

    _, message = route(intent, confirm_callback=_console_confirm)
    return message, False


def run() -> None:
    """Start the interactive JARVIS console loop."""
    print("=" * 40)
    print("J.A.R.V.I.S")
    print("Personal AI Assistant")
    print("=" * 40)
    print(f"\n{ASSISTANT_NAME}: Systems online.\n")
    logger.info("JARVIS started.")

    while True:
        try:
            text = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print(f"\n{ASSISTANT_NAME}: Shutting down. Goodbye.")
            logger.info("JARVIS stopped via interrupt.")
            break

        if not text:
            continue

        response, should_exit = handle_input(text)
        print(f"{ASSISTANT_NAME}: {response}\n")

        if should_exit:
            logger.info("JARVIS stopped via exit command.")
            break
