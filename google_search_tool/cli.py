"""
cli.py
------
Command-line interface for google_search_tool.

Usage
-----
After installing the package::

    gsearch "python asyncio tutorial"
    gsearch "openai news" --count 5
    gsearch --headless false "test me!"
    gsearch --headless true  "test me!"
    gsearch --no-headless "debug test"
    gsearch "site:github.com playwright" -n 3 --headless false

The --headless flag accepts true/false as a value OR can be used as a
bare switch (--no-headless).  Both styles are equivalent:

    gsearch --headless false "query"
    gsearch --no-headless   "query"
"""

from __future__ import annotations

import argparse
import asyncio
import sys

from .searcher import google_search


def _parse_headless(value: str) -> bool:
    """Accept 'true'/'false'/'1'/'0'/'yes'/'no' as boolean strings."""
    if value.lower() in ("true", "1", "yes"):
        return True
    if value.lower() in ("false", "0", "no"):
        return False
    raise argparse.ArgumentTypeError(
        f"Invalid value for --headless: '{value}'.  Use true or false."
    )


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gsearch",
        description="Human-paced Google search from the command line.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  gsearch \"best python libraries\"\n"
            "  gsearch --headless false \"test me!\"\n"
            "  gsearch --count 5 \"openai news\"\n"
            "  gsearch -n 3 --headless false \"site:github.com playwright\"\n"
        ),
    )
    parser.add_argument("query", help="Search query string")
    parser.add_argument(
        "-n",
        "--count",
        type=int,
        default=10,
        metavar="N",
        help="Number of results to return (default: 10)",
    )

    # --headless true/false  (value style — your preferred usage)
    headless_group = parser.add_mutually_exclusive_group()
    headless_group.add_argument(
        "--headless",
        type=_parse_headless,
        default=True,
        metavar="BOOL",
        help="Run headless: true or false (default: true)",
    )
    # --no-headless  (flag style — backwards-compatible shorthand)
    headless_group.add_argument(
        "--no-headless",
        dest="headless",
        action="store_false",
        help="Show the browser window (same as --headless false)",
    )

    parser.add_argument(
        "--cookie-file",
        default=None,
        metavar="PATH",
        help="Path to cookie JSON file for session persistence",
    )
    return parser


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    print(f"Searching Google for: '{args.query}'\n")

    try:
        results = asyncio.run(
            google_search(
                args.query,
                num_results=args.count,
                headless=args.headless,
                cookie_file=args.cookie_file,
            )
        )
    except KeyboardInterrupt:
        print("\nSearch cancelled.", file=sys.stderr)
        sys.exit(1)

    if not results:
        print("No results found.")
        sys.exit(0)

    for i, r in enumerate(results, 1):
        print(f"{i}. {r['title']}")
        print(f"   URL:     {r['url']}")
        if r.get("display_url"):
            print(f"   Display: {r['display_url']}")
        if r.get("snippet"):
            print(f"   Snippet: {r['snippet']}")
        print()
