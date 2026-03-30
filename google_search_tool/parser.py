"""
parser.py
---------
HTML parsing logic for Google search results pages.

Intentionally kept separate from the browser automation so it can be unit-
tested independently using saved HTML fixtures.
"""

from __future__ import annotations

from typing import TypedDict

from bs4 import BeautifulSoup


class SearchResult(TypedDict):
    title: str
    url: str
    display_url: str | None
    snippet: str | None


def parse_results(html: str, num_results: int = 10) -> list[SearchResult]:
    """
    Parse Google SERP HTML and return a list of organic results.

    Parameters
    ----------
    html:
        Raw page HTML string as returned by Playwright's ``page.content()``.
    num_results:
        Maximum number of results to return.

    Returns
    -------
    list[SearchResult]
        Each entry contains ``title``, ``url``, ``display_url``, and
        ``snippet``.  ``display_url`` and ``snippet`` may be ``None`` if
        Google does not include them for a particular result.
    """
    soup = BeautifulSoup(html, "lxml")
    results: list[SearchResult] = []

    for container in soup.select("div.tF2Cxc"):
        title_el = container.select_one("h3.LC20lb, h3")
        link_el = container.select_one("div.yuRUbf a, a[ping]")
        snippet_el = container.select_one("div.VwiC3b, span.aCOpRe")
        display_el = container.select_one("cite, span.tjvcx")

        title = title_el.get_text(strip=True) if title_el else None
        href = link_el.get("href") if link_el else None
        snippet = snippet_el.get_text(strip=True) if snippet_el else None
        display_url = display_el.get_text(strip=True) if display_el else None

        if title and href and href.startswith("http"):
            results.append(
                SearchResult(
                    title=title,
                    url=href,
                    display_url=display_url,
                    snippet=snippet,
                )
            )

        if len(results) >= num_results:
            break

    return results
