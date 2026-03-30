#!/usr/bin/env bash
# -----------------------------------------------------------------------
# install.sh  –  One-shot installer for google_search_tool
#
# Run from inside the google_search_tool/ package directory:
#
#   chmod +x install.sh
#   ./install.sh
#
# This will:
#   1. Install the Python package in editable mode (pip install -e .)
#   2. Install Playwright's Chromium browser binary
#   3. Verify the import works
# -----------------------------------------------------------------------

set -euo pipefail

echo "==> Installing Python dependencies..."
pip install -e ".[dev]"

echo ""
echo "==> Installing Playwright browser (Chromium)..."
python -m playwright install chromium
pip install undetected-playwright

echo ""
echo "==> Verifying import..."
python -c "import google_search_tool; print('  google_search_tool', google_search_tool.__version__, '— OK')"

echo ""
echo "✅  Installation complete."
echo ""
echo "Quick test:"
echo "  python -c \"from google_search_tool import search; print(search('hello world', num_results=3))\""
echo ""
echo "CLI:"
echo "  google-search \"your query here\""
echo "  google-search \"your query\" --count 5 --no-headless"
