"""
tools/screenshots.py

Captures desktop screenshots and saves them with a timestamped filename
into data/screenshots/. Kept as its own tool (rather than folded into
system.py) because Version 6 (vision) will extend this file to analyze
captured images.
"""

from __future__ import annotations

from datetime import datetime

from config import SCREENSHOTS_DIR
from utils.logger import get_logger

logger = get_logger(__name__)


def take_screenshot() -> tuple[bool, str]:
    """Capture the screen and save it to data/screenshots/.

    Imports pyautogui lazily so environments without a display (e.g. a
    headless test runner) can still import this module without error.
    """
    try:
        import pyautogui
    except Exception as exc:  # ImportError, or display-related errors on import
        logger.error("pyautogui unavailable: %s", exc)
        return False, "Screenshot capability isn't available on this system."

    timestamp = datetime.now().strftime("%Y_%m_%d_%H%M%S")
    filename = f"screenshot_{timestamp}.png"
    filepath = SCREENSHOTS_DIR / filename

    try:
        image = pyautogui.screenshot()
        image.save(filepath)
    except Exception as exc:
        logger.error("Screenshot capture failed: %s", exc)
        return False, "I couldn't take a screenshot."

    logger.info("Saved screenshot: %s", filepath)
    return True, f"Screenshot saved as {filename}."
