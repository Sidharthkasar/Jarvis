"""
tools/keyboard.py

Keyboard automation, restricted to a fixed allow-list of safe key
combinations. This is a Phase 3 capability — the module exists now so
the architecture is ready, but the command parser does not route to it
yet in Phase 1.

Deliberately NOT implemented: arbitrary key sequences from AI-generated
or user-generated text. Only the exact actions below can ever fire.
"""

from __future__ import annotations

from config import ENABLE_KEYBOARD_AUTOMATION
from utils.logger import get_logger

logger = get_logger(__name__)

# Fixed allow-list: action name -> pyautogui hotkey arguments.
SAFE_KEY_ACTIONS: dict[str, tuple[str, ...]] = {
    "press enter": ("enter",),
    "press escape": ("esc",),
    "press tab": ("tab",),
    "copy": ("ctrl", "c"),
    "paste": ("ctrl", "v"),
    "select all": ("ctrl", "a"),
}


def run_key_action(action: str) -> tuple[bool, str]:
    """Execute one allow-listed key action. Rejects anything not on the list."""
    if not ENABLE_KEYBOARD_AUTOMATION:
        return False, "Keyboard automation is disabled in configuration."

    keys = SAFE_KEY_ACTIONS.get(action.lower())
    if keys is None:
        logger.warning("Rejected non-allow-listed keyboard action: %s", action)
        return False, f"'{action}' isn't a permitted keyboard action."

    try:
        import pyautogui

        pyautogui.hotkey(*keys)
    except Exception as exc:
        logger.error("Keyboard action failed (%s): %s", action, exc)
        return False, "I couldn't perform that keyboard action."

    logger.info("Executed keyboard action: %s", action)
    return True, f"Done: {action}."
