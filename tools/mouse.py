"""
tools/mouse.py

Mouse automation. This is the highest-risk capability in JARVIS since
it can interact with anything visible on screen, so it stays disabled
by default (ENABLE_MOUSE_AUTOMATION=false) until the user opts in via
.env. This is a Phase 3 capability — not wired into the router yet.
"""

from __future__ import annotations

from config import ENABLE_MOUSE_AUTOMATION
from utils.logger import get_logger

logger = get_logger(__name__)


def _check_enabled() -> tuple[bool, str] | None:
    if not ENABLE_MOUSE_AUTOMATION:
        return False, "Mouse automation is disabled. Set ENABLE_MOUSE_AUTOMATION=true to enable it."
    return None


def move_mouse(x: int, y: int) -> tuple[bool, str]:
    blocked = _check_enabled()
    if blocked:
        return blocked
    try:
        import pyautogui

        pyautogui.moveTo(x, y)
    except Exception as exc:
        logger.error("Mouse move failed: %s", exc)
        return False, "I couldn't move the mouse."
    return True, f"Moved mouse to ({x}, {y})."


def click() -> tuple[bool, str]:
    blocked = _check_enabled()
    if blocked:
        return blocked
    try:
        import pyautogui

        pyautogui.click()
    except Exception as exc:
        logger.error("Mouse click failed: %s", exc)
        return False, "I couldn't click."
    return True, "Clicked."


def double_click() -> tuple[bool, str]:
    blocked = _check_enabled()
    if blocked:
        return blocked
    try:
        import pyautogui

        pyautogui.doubleClick()
    except Exception as exc:
        logger.error("Mouse double click failed: %s", exc)
        return False, "I couldn't double-click."
    return True, "Double-clicked."


def scroll(amount: int) -> tuple[bool, str]:
    blocked = _check_enabled()
    if blocked:
        return blocked
    try:
        import pyautogui

        pyautogui.scroll(amount)
    except Exception as exc:
        logger.error("Mouse scroll failed: %s", exc)
        return False, "I couldn't scroll."
    return True, "Scrolled."
