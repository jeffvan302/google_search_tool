"""
example.py
----------
Demonstrates all three ways to use google_search_tool.
Run this after installing the package:

    python example.py
"""

import asyncio
from google_search_tool import google_search, search

# ── 1. Sync wrapper – simplest call site ────────────────────────────────────
print("=== Sync search (headless, 3 results) ===")
results = search("Python asyncio tutorial", num_results=3)
for i, r in enumerate(results, 1):
    print(f"  {i}. {r['title']}")
    print(f"     {r['url']}")
print()

# ── 2. Async – more control, same defaults ───────────────────────────────────
print("=== Async search (headless, 5 results) ===")
results = asyncio.run(google_search("playwright python docs", num_results=5))
for i, r in enumerate(results, 1):
    print(f"  {i}. {r['title']}")
    print(f"     {r['url']}")
    if r.get("snippet"):
        print(f"     {r['snippet'][:80]}...")
print()

# ── 3. Visible browser ──────────────────────────────────────────────────────
# Uncomment to watch the browser in action:
#
# print("=== Visible browser ===")
# results = asyncio.run(google_search("hello world", headless=False, num_results=3))
# for r in results:
#     print(f"  {r['title']}  ->  {r['url']}")
