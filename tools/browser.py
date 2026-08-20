"""
tools/browser.py

Opens websites in the user's default browser using Python's standard
`webbrowser` module. Kept separate from desktop application launching
(tools/applications.py) since websites and native apps have different
failure modes and will grow independently (Version 5 adds full browser
automation here).
"""

from __future__ import annotations

import webbrowser

from utils.logger import get_logger

logger = get_logger(__name__)


def open_website(site: str, url: str | None) -> tuple[bool, str]:
    """Open a known website by short name.

    `url` is resolved by the parser against KNOWN_WEBSITES. If it's
    None, the site wasn't recognized and we say so rather than guessing
    at a URL.
    """
    if not url:
        logger.warning("Unrecognized website requested: %s", site)
        return False, f"I don't know the website '{site}'. Try adding it to KNOWN_WEBSITES."

    try:
        opened = webbrowser.open(url)
    except Exception as exc:  # webbrowser can raise platform-specific errors
        logger.error("Failed to open website %s (%s): %s", site, url, exc)
        return False, f"I couldn't open {site}."

    if not opened:
        logger.warning("webbrowser.open reported failure for %s", url)
        return False, f"I couldn't open {site}."

    logger.info("Opened website: %s (%s)", site, url)
    return True, f"Opening {site}."
