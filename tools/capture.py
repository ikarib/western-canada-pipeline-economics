"""Run via uv run --with playwright python tools/capture.py with Edge installed."""

import subprocess
import sys
import time

from playwright.sync_api import sync_playwright

p = subprocess.Popen(
    [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        "app.py",
        "--server.address=127.0.0.1",
        "--server.port=8537",
        "--server.headless=true",
    ],
    stdout=subprocess.DEVNULL,
)
try:
    time.sleep(4)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": 1500, "height": 1000})
        page.goto("http://127.0.0.1:8537")
        page.locator(".js-plotly-plot").nth(1).wait_for(timeout=60000)
        page.wait_for_timeout(1200)
        page.screenshot(path="reports/overview.png", full_page=True)
        browser.close()
finally:
    p.terminate()
