"""
searcher.py
-----------
Core browser automation that drives a human-paced Google search.

Uses Playwright with stealth patches (via undetected-playwright) to reduce
the chance of bot-detection.  Cookies are persisted to a local JSON file so
subsequent searches reuse an existing Google session.
"""

from __future__ import annotations

from pathlib import Path

from playwright.async_api import async_playwright, Page

from ._browser import build_context, new_stealth_page
from .delays import (
    page_load_delay,
    click_delay,
    pre_submit_delay,
    post_results_delay,
    keystroke_delay,
)
from .parser import SearchResult, parse_results

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_COOKIE_FILE = Path("google_cookies.json")


async def _type_humanly(page: Page, selector: str, text: str) -> None:
    """Click a field and type *text* one character at a time with random pauses."""
    await page.click(selector)
    for char in text:
        await page.keyboard.type(char)
        await keystroke_delay()


async def _accept_cookies(page: Page) -> None:
    """Dismiss Google's cookie consent banner if it appears."""
    try:
        await page.click("button:has-text('Accept all')", timeout=3000)
        await click_delay()
    except Exception:
        pass  # Banner not shown — that's fine


# ---------------------------------------------------------------------------
# Public async API
# ---------------------------------------------------------------------------

async def google_search(
    query: str,
    num_results: int = 10,
    headless: bool = True,
    cookie_file: str | Path | None = None,
) -> list[SearchResult]:
    """
    Perform a Google search and return parsed organic results.

    Parameters
    ----------
    query:
        The search string to submit to Google.
    num_results:
        How many organic results to return (default 10).
    headless:
        Run the browser without a visible window (default ``True``).
        Set to ``False`` to watch the browser while debugging.
    cookie_file:
        Path to a JSON file used to persist/restore the Google session.
        Defaults to ``google_cookies.json`` in the current working directory.

    Returns
    -------
    list[SearchResult]
        Up to *num_results* dicts, each with keys
        ``title``, ``url``, ``display_url``, and ``snippet``.
    """
    global _COOKIE_FILE
    if cookie_file is not None:
        _COOKIE_FILE = Path(cookie_file)

    async with async_playwright() as p:
        context = await build_context(p, headless=headless, cookie_file=_COOKIE_FILE)
        page = await new_stealth_page(context)

        # Navigate to Google
        await page.goto("https://www.google.com", wait_until="domcontentloaded")
        await page_load_delay()

        await _accept_cookies(page)

        # Type the query and submit
        await _type_humanly(page, 'textarea[name="q"]', query)
        await pre_submit_delay()
        await page.keyboard.press("Enter")

        await page.wait_for_load_state("networkidle")
        await post_results_delay()

        # Persist session cookies for next time
        await context.storage_state(path=str(_COOKIE_FILE))

        html = await page.content()
        results = parse_results(html, num_results=num_results)

        await context.browser.close()  # type: ignore[union-attr]
        return results
