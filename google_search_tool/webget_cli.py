"""
webget_cli.py
-------------
Command-line interface for the webget module.

Installed as the ``gfetch`` command.

Usage examples
--------------
::

    # Print plain text from a URL
    gfetch https://example.com

    # Save the rendered HTML to a file
    gfetch https://example.com --html page.html

    # Save as PDF (default filename derived from URL)
    gfetch https://example.com --pdf

    # Save as PDF to a specific path
    gfetch https://example.com --pdf ~/Downloads/page.pdf

    # Save both HTML and PDF
    gfetch https://example.com --html page.html --pdf page.pdf

    # Use a visible browser window
    gfetch https://example.com --headless false --pdf

    # Use Letter paper and no background graphics
    gfetch https://example.com --pdf report.pdf --format Letter --no-background

    # Wait only for DOM ready (faster for heavy JS pages)
    gfetch https://example.com --wait domcontentloaded
"""

from __future__ import annotations

import argparse
import asyncio
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

from .webget import fetch_page, fetch_pdf


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _url_to_filename(url: str, ext: str) -> str:
    """Derive a safe filename from *url* when none is specified."""
    parsed = urlparse(url)
    base = parsed.netloc + parsed.path
    safe = re.sub(r"[^a-zA-Z0-9_.-]", "_", base).strip("_")
    safe = re.sub(r"_+", "_", safe)
    return f"{safe[:60]}.{ext}"


def _parse_headless(value: str) -> bool:
    if value.lower() in ("true", "1", "yes"):
        return True
    if value.lower() in ("false", "0", "no"):
        return False
    raise argparse.ArgumentTypeError(
        f"Invalid value for --headless: '{value}'.  Use true or false."
    )


# ---------------------------------------------------------------------------
# Argument parser
# ---------------------------------------------------------------------------

def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gfetch",
        description="Fetch a URL with a full browser — returns text, HTML, and/or PDF.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  gfetch https://example.com\n"
            "  gfetch https://example.com --pdf\n"
            "  gfetch https://example.com --pdf ~/Downloads/page.pdf\n"
            "  gfetch https://example.com --html page.html --pdf page.pdf\n"
            "  gfetch https://example.com --headless false --pdf\n"
            "  gfetch https://example.com --wait domcontentloaded --pdf report.pdf\n"
        ),
    )

    parser.add_argument("url", help="URL to fetch")

    # Output modes
    parser.add_argument(
        "--pdf",
        nargs="?",
        const="__auto__",
        metavar="PATH",
        help=(
            "Save the page as a PDF.  PATH is optional — if omitted, "
            "a filename is generated from the URL."
        ),
    )
    parser.add_argument(
        "--html",
        nargs="?",
        const="__auto__",
        metavar="PATH",
        help=(
            "Save the rendered HTML to a file.  PATH is optional — if omitted, "
            "a filename is generated from the URL."
        ),
    )

    # Browser options
    headless_group = parser.add_mutually_exclusive_group()
    headless_group.add_argument(
        "--headless",
        type=_parse_headless,
        default=True,
        metavar="BOOL",
        help="Run headless: true or false (default: true)",
    )
    headless_group.add_argument(
        "--no-headless",
        dest="headless",
        action="store_false",
        help="Show the browser window (same as --headless false)",
    )

    # PDF-specific options
    parser.add_argument(
        "--format",
        default="A4",
        metavar="FMT",
        dest="page_format",
        help="PDF paper format: A4 (default), Letter, Legal, A3, etc.",
    )
    parser.add_argument(
        "--no-background",
        dest="print_background",
        action="store_false",
        default=True,
        help="Omit background colours and images from PDF",
    )

    # Load strategy
    parser.add_argument(
        "--wait",
        default="networkidle",
        metavar="EVENT",
        dest="wait_until",
        choices=["load", "domcontentloaded", "networkidle"],
        help=(
            "Playwright load event to wait for before capturing. "
            "Options: load, domcontentloaded, networkidle (default)"
        ),
    )

    parser.add_argument(
        "--cookie-file",
        default=None,
        metavar="PATH",
        help="Path to cookie JSON file for session persistence",
    )

    return parser


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    want_pdf  = args.pdf  is not None
    want_html = args.html is not None
    # Default: print text to stdout when neither --pdf nor --html given
    print_text = not want_pdf and not want_html

    print(f"Fetching: {args.url}", file=sys.stderr)

    # ---- Determine output paths -------------------------------------------
    pdf_path: str | None = None
    if want_pdf:
        pdf_path = (
            _url_to_filename(args.url, "pdf")
            if args.pdf == "__auto__"
            else args.pdf
        )

    html_path: str | None = None
    if want_html:
        html_path = (
            _url_to_filename(args.url, "html")
            if args.html == "__auto__"
            else args.html
        )

    # ---- Fetch page content -----------------------------------------------
    try:
        page_result = asyncio.run(
            fetch_page(
                args.url,
                headless=args.headless,
                cookie_file=args.cookie_file,
                wait_until=args.wait_until,
            )
        )
    except KeyboardInterrupt:
        print("\nCancelled.", file=sys.stderr)
        sys.exit(1)

    # ---- Fetch PDF (separate browser pass — pdf() needs fresh page) --------
    if want_pdf:
        try:
            pdf_result = asyncio.run(
                fetch_pdf(
                    args.url,
                    output_path=pdf_path,
                    headless=True,        # pdf() always needs headless
                    cookie_file=args.cookie_file,
                    wait_until=args.wait_until,
                    print_background=args.print_background,
                    page_format=args.page_format,
                )
            )
            saved = pdf_result["path"] or pdf_path
            print(f"PDF saved → {saved}", file=sys.stderr)
        except KeyboardInterrupt:
            print("\nCancelled.", file=sys.stderr)
            sys.exit(1)

    # ---- Save HTML --------------------------------------------------------
    if want_html:
        out = Path(html_path).expanduser().resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page_result["html"], encoding="utf-8")
        print(f"HTML saved → {out}", file=sys.stderr)

    # ---- Print text to stdout ---------------------------------------------
    if print_text:
        print(page_result["text"])
