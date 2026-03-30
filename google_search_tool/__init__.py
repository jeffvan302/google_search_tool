"""
google_search_tool
==================
A human-paced Google search and page-fetch library powered by Playwright.

Search quickstart
-----------------
Async::

    import asyncio
    from google_search_tool import google_search

    results = asyncio.run(google_search("best python libraries 2024"))
    for r in results:
        print(r["title"], r["url"])

Sync wrapper::

    from google_search_tool import search

    for r in search("openai gpt-4o", num_results=5):
        print(r["title"])

Fetch a page (HTML + text)::

    from google_search_tool import get_page

    result = get_page("https://example.com")
    print(result["text"])

Fetch a page as PDF::

    from google_search_tool import get_pdf

    result = get_pdf("https://example.com", output_path="page.pdf")
    print("Saved to:", result["path"])
"""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List

from .parser import SearchResult, parse_results
from .searcher import google_search
from .webget import (
    PageResult,
    PdfResult,
    fetch_page,
    fetch_pdf,
    get_page,
    get_pdf,
)

__all__ = [
    # Search
    "google_search",   # async search
    "search",          # sync search wrapper
    "parse_results",   # parse saved SERP HTML
    "SearchResult",    # TypedDict

    # Webget
    "fetch_page",      # async — fetch rendered HTML + text
    "fetch_pdf",       # async — fetch page as PDF bytes
    "get_page",        # sync wrapper for fetch_page
    "get_pdf",         # sync wrapper for fetch_pdf
    "PageResult",      # TypedDict
    "PdfResult",       # TypedDict
]

__version__ = "0.1.0"


def search(
    query: str,
    num_results: int = 10,
    headless: bool = True,
    cookie_file: str | Path | None = None,
) -> List[SearchResult]:
    """
    Synchronous wrapper around :func:`google_search`.

    Parameters
    ----------
    query:
        The search string.
    num_results:
        Maximum number of results to return (default 10).
    headless:
        Run headless (default ``True``).  Pass ``False`` to see the browser.
    cookie_file:
        Path to persist/restore the Google session cookie state.
    """
    return asyncio.run(
        google_search(
            query,
            num_results=num_results,
            headless=headless,
            cookie_file=cookie_file,
        )
    )
