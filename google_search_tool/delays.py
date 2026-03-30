"""
delays.py
---------
Randomised, human-paced delay helpers.

All timings are expressed in milliseconds and converted internally to seconds
for asyncio.sleep().  The defaults are tuned to feel natural without being
excessively slow.
"""

import asyncio
import random


# ---------------------------------------------------------------------------
# Tuneable defaults (milliseconds)
# ---------------------------------------------------------------------------

# Pause after a page finishes loading before doing anything.
PAGE_LOAD_DELAY = (800, 2000)

# Pause between individual keystrokes while "typing".
KEYSTROKE_DELAY = (50, 180)

# Short pause after clicking something (e.g. a cookie banner button).
CLICK_DELAY = (350, 900)

# Pause after finishing the search query text, right before pressing Enter.
PRE_SUBMIT_DELAY = (200, 700)

# Pause after the results page has loaded before scraping.
POST_RESULTS_DELAY = (700, 1800)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _ms_to_s(value: float) -> float:
    """Convert milliseconds to seconds."""
    return value / 1000.0


async def delay(min_ms: float, max_ms: float) -> None:
    """Sleep for a uniformly random duration between *min_ms* and *max_ms* ms."""
    await asyncio.sleep(_ms_to_s(random.uniform(min_ms, max_ms)))


async def page_load_delay(
    min_ms: float = PAGE_LOAD_DELAY[0],
    max_ms: float = PAGE_LOAD_DELAY[1],
) -> None:
    """Pause after navigating to a new page."""
    await delay(min_ms, max_ms)


async def keystroke_delay(
    min_ms: float = KEYSTROKE_DELAY[0],
    max_ms: float = KEYSTROKE_DELAY[1],
) -> None:
    """Pause between individual characters while typing."""
    await delay(min_ms, max_ms)


async def click_delay(
    min_ms: float = CLICK_DELAY[0],
    max_ms: float = CLICK_DELAY[1],
) -> None:
    """Short pause after clicking a UI element."""
    await delay(min_ms, max_ms)


async def pre_submit_delay(
    min_ms: float = PRE_SUBMIT_DELAY[0],
    max_ms: float = PRE_SUBMIT_DELAY[1],
) -> None:
    """Pause after finishing typing, before pressing Enter."""
    await delay(min_ms, max_ms)


async def post_results_delay(
    min_ms: float = POST_RESULTS_DELAY[0],
    max_ms: float = POST_RESULTS_DELAY[1],
) -> None:
    """Pause after the results page has loaded."""
    await delay(min_ms, max_ms)
