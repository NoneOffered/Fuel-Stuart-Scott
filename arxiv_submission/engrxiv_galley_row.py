"""Dump galley row actions for submission 8018."""
import os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

os.environ["PYTHONUNBUFFERED"] = "1"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent
out = ROOT / "engrxiv_dbg"
REPO = ROOT.parent
email, password = (REPO / "pwd-arxiv.txt").read_text(encoding="utf-8").strip().splitlines()[:2]

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1400, "height": 1000})
    page = context.new_page()
    page.set_default_timeout(45000)
    page.goto("https://engrxiv.org/index.php/engrxiv/login", wait_until="domcontentloaded")
    page.fill("#username", "andrewsmallbone")
    page.fill("#password", password)
    page.locator("button[type=submit], input[type=submit]").first.click()
    page.wait_for_timeout(2500)
    page.goto("https://engrxiv.org/submission/wizard/2?submissionId=8018", wait_until="domcontentloaded")
    page.wait_for_timeout(3500)
    page.screenshot(path=str(out / "w2_row.png"), full_page=True)
    (out / "w2_row.txt").write_text(page.inner_text("body"), encoding="utf-8")
    html = page.content()
    (out / "w2_row.html").write_text(html, encoding="utf-8")
    # print links in galley grid
    links = page.evaluate(
        """() => Array.from(document.querySelectorAll('a, button')).map(el => ({
            id: el.id, href: el.getAttribute('href'), cls: el.className && el.className.toString().slice(0,120),
            text: (el.innerText||'').trim().slice(0,80), title: el.getAttribute('title')
        })).filter(x => /galley|file|edit|setting|upload|pdf/i.test(JSON.stringify(x)))"""
    )
    for x in links:
        print(x)
    browser.close()
