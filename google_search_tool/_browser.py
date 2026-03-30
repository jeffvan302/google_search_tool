"""
_browser.py
-----------
Shared Playwright browser/context helpers used by both searcher.py and
webget.py.  Not part of the public API.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from playwright.async_api import BrowserContext, Page

# ---------------------------------------------------------------------------
# Shared constants
# ---------------------------------------------------------------------------

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/122.0.0.0 Safari/537.36"
)

STEALTH_SCRIPT = """
Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
Object.defineProperty(navigator, 'plugins',   { get: () => [1, 2, 3] });
Object.defineProperty(navigator, 'languages', { get: () => ['en-US', 'en'] });
window.chrome = { runtime: {} };
"""

LAUNCH_ARGS = [
    "--no-sandbox",
    "--disable-blink-features=AutomationControlled",
    "--start-maximized",
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

async def build_context(
    p: Any,
    headless: bool,
    cookie_file: Path | None = None,
) -> BrowserContext:
    """
    Launch a stealth-configured Chromium context.

    Tries ``undetected-playwright`` first; falls back to stock Playwright
    silently if the package is not installed.
    """
    try:
        from undetected_playwright.async_api import (  # type: ignore
            async_playwright as _up,
        )
        async with _up() as up:
            browser = await up.chromium.launch(headless=headless, args=LAUNCH_ARGS)
    except (ImportError, Exception):
        browser = await p.chromium.launch(headless=headless, args=LAUNCH_ARGS)

    storage = str(cookie_file) if (cookie_file and cookie_file.exists()) else None

    context = await browser.new_context(
        user_agent=USER_AGENT,
        viewport={"width": 1280, "height": 800},
        locale="en-US",
        timezone_id="America/New_York",
        storage_state=storage,
    )
    return context


async def new_stealth_page(context: BrowserContext) -> Page:
    """Create a page with the navigator stealth overrides injected."""
    page = await context.new_page()
    await page.add_init_script(STEALTH_SCRIPT)
    return page
