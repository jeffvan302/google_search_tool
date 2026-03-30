"""
webget.py
---------
Fetch any URL with a full Playwright browser and return either rendered HTML,
plain text, or a PDF of the page — all using the same stealth context as the
search module.

Two main async functions are exposed:

    fetch_page(url)  →  PageResult  (html + extracted text)
    fetch_pdf(url)   →  PdfResult   (pdf bytes + optional saved path)

Sync convenience wrappers ``get_page()`` and ``get_pdf()`` are also provided.
"""

from __future__ import annotations

import asyncio
import warnings
from pathlib import Path
from typing import TypedDict

from bs4 import BeautifulSoup
from playwright.async_api import async_playwright

from ._browser import build_context, new_stealth_page
from .delays import page_load_delay, post_results_delay

# ---------------------------------------------------------------------------
# Return-type TypedDicts
# ---------------------------------------------------------------------------

class PageResult(TypedDict):
    """Result returned by :func:`fetch_page`."""
    url: str          # Final URL after any redirects
    html: str         # Full rendered HTML (after JavaScript execution)
    text: str         # Plain text extracted from the rendered page


class PdfResult(TypedDict):
    """Result returned by :func:`fetch_pdf`."""
    url: str            # Final URL after any redirects
    pdf_bytes: bytes    # Raw PDF bytes
    path: str | None    # Absolute path where the PDF was saved, or None


# ---------------------------------------------------------------------------
# Internal helper
# ---------------------------------------------------------------------------

def _extract_text(html: str) -> str:
    """Strip all HTML tags and return clean readable text."""
    soup = BeautifulSoup(html, "lxml")
    # Remove script / style noise before extracting text
    for tag in soup(["script", "style", "noscript", "meta", "head"]):
        tag.decompose()
    lines = (line.strip() for line in soup.get_text(separator="\n").splitlines())
    return "\n".join(line for line in lines if line)


# ---------------------------------------------------------------------------
# Async API
# ---------------------------------------------------------------------------

async def fetch_page(
    url: str,
    headless: bool = True,
    cookie_file: str | Path | None = None,
    wait_until: str = "networkidle",
) -> PageResult:
    """
    Load *url* in a full Playwright browser and return the rendered page.

    JavaScript is fully executed before the content is captured, so
    single-page apps and lazy-loaded content are included.

    Parameters
    ----------
    url:
        The URL to fetch.
    headless:
        Run the browser without a window (default ``True``).
        Set to ``False`` to watch it load.
    cookie_file:
        Path to a JSON session file for cookie persistence.
    wait_until:
        Playwright load event to wait for before capturing.
        Options: ``"load"``, ``"domcontentloaded"``, ``"networkidle"`` (default).
        Use ``"domcontentloaded"`` for faster fetches on heavy pages.

    Returns
    -------
    PageResult
        Dict with keys ``url``, ``html``, and ``text``.
    """
    cookie_path = Path(cookie_file) if cookie_file else None

    async with async_playwright() as p:
        context = await build_context(p, headless=headless, cookie_file=cookie_path)
        page = await new_stealth_page(context)

        response = await page.goto(url, wait_until=wait_until)
        await page_load_delay()

        # Small extra pause to let any lazy JS settle
        await post_results_delay()

        final_url = page.url
        html = await page.content()
        text = _extract_text(html)

        await context.browser.close()  # type: ignore[union-attr]

    return PageResult(url=final_url, html=html, text=text)


async def fetch_pdf(
    url: str,
    output_path: str | Path | None = None,
    headless: bool = True,
    cookie_file: str | Path | None = None,
    wait_until: str = "networkidle",
    print_background: bool = True,
    page_format: str = "A4",
) -> PdfResult:
    """
    Load *url* and export the page as a PDF.

    Playwright's PDF export renders the page exactly as Chrome's
    "Print to PDF" would — background colours, images, and all.

    .. note::
        Playwright's ``page.pdf()`` only works in **headless** mode.
        If you pass ``headless=False``, it will be overridden to ``True``
        automatically and a warning will be issued.

    Parameters
    ----------
    url:
        The URL to capture.
    output_path:
        Where to save the PDF file.  If omitted, the PDF is returned as
        bytes only and not written to disk.  Directories are created
        automatically if they don't exist.
    headless:
        Must be ``True`` for PDF export (Playwright limitation).
        Passing ``False`` will be silently corrected to ``True``.
    cookie_file:
        Path to a JSON session file for cookie persistence.
    wait_until:
        Playwright load event to wait for before capturing the PDF.
    print_background:
        Include background colours and images (default ``True``).
    page_format:
        Paper format — ``"A4"`` (default), ``"Letter"``, ``"Legal"``, etc.

    Returns
    -------
    PdfResult
        Dict with keys ``url``, ``pdf_bytes``, and ``path``
        (``None`` when *output_path* was not provided).
    """
    if not headless:
        warnings.warn(
            "fetch_pdf: Playwright's PDF export requires headless mode. "
            "Forcing headless=True.",
            stacklevel=2,
        )
        headless = True

    cookie_path = Path(cookie_file) if cookie_file else None

    async with async_playwright() as p:
        context = await build_context(p, headless=headless, cookie_file=cookie_path)
        page = await new_stealth_page(context)

        await page.goto(url, wait_until=wait_until)
        await page_load_delay()
        await post_results_delay()

        final_url = page.url

        pdf_bytes = await page.pdf(
            format=page_format,
            print_background=print_background,
        )

        await context.browser.close()  # type: ignore[union-attr]

    saved_path: str | None = None
    if output_path is not None:
        out = Path(output_path).expanduser().resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(pdf_bytes)
        saved_path = str(out)

    return PdfResult(url=final_url, pdf_bytes=pdf_bytes, path=saved_path)


# ---------------------------------------------------------------------------
# Sync convenience wrappers
# ---------------------------------------------------------------------------

def get_page(
    url: str,
    headless: bool = True,
    cookie_file: str | Path | None = None,
    wait_until: str = "networkidle",
) -> PageResult:
    """
    Synchronous wrapper around :func:`fetch_page`.

    Same parameters and return value.  Use this when you don't want to
    manage an asyncio event loop yourself.
    """
    return asyncio.run(
        fetch_page(
            url,
            headless=headless,
            cookie_file=cookie_file,
            wait_until=wait_until,
        )
    )


def get_pdf(
    url: str,
    output_path: str | Path | None = None,
    headless: bool = True,
    cookie_file: str | Path | None = None,
    wait_until: str = "networkidle",
    print_background: bool = True,
    page_format: str = "A4",
) -> PdfResult:
    """
    Synchronous wrapper around :func:`fetch_pdf`.

    Same parameters and return value.
    """
    return asyncio.run(
        fetch_pdf(
            url,
            output_path=output_path,
            headless=headless,
            cookie_file=cookie_file,
            wait_until=wait_until,
            print_background=print_background,
            page_format=page_format,
        )
    )
