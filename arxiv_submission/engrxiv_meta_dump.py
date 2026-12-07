"""Advance to metadata step and dump all fields."""
import os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

os.environ["PYTHONUNBUFFERED"] = "1"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent
out = ROOT / "engrxiv_dbg"
REPO = ROOT.parent
email, password = (REPO / "pwd-arxiv.txt").read_text(encoding="utf-8").strip().splitlines()[:2]

def dump(page, name):
    page.screenshot(path=str(out / f"{name}.png"), full_page=True)
    (out / f"{name}.html").write_text(page.content(), encoding="utf-8")
    (out / f"{name}.txt").write_text(page.inner_text("body")[:20000], encoding="utf-8")
    print(f"== {name} {page.url}")
    print(page.inner_text("body")[:3500])
    print("---FIELDS---")
    for loc in page.locator("input, select, textarea, button").all()[:200]:
        try:
            info = loc.evaluate(
                """el => ({
                    tag: el.tagName, type: el.getAttribute('type'), name: el.getAttribute('name'),
                    id: el.id, text: (el.innerText || el.value || '').trim().slice(0, 100)
                })"""
            )
            if info["name"] or info["type"] in ("submit", "checkbox", "radio") or info["text"]:
                print(info)
        except Exception:
            pass

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1400, "height": 1200})
    page = context.new_page()
    page.set_default_timeout(60000)
    page.goto("https://engrxiv.org/index.php/engrxiv/login", wait_until="domcontentloaded")
    page.fill("#username", "andrewsmallbone")
    page.fill("#password", password)
    page.locator("button[type=submit], input[type=submit]").first.click()
    page.wait_for_timeout(2500)
    page.goto("https://engrxiv.org/submission/wizard/3?submissionId=8018", wait_until="domcontentloaded")
    page.wait_for_timeout(4000)
    dump(page, "meta0")
    if "Enter Metadata" not in page.inner_text("body") and "Title" not in page.inner_text("body"):
        page.goto("https://engrxiv.org/submission/wizard/2?submissionId=8018", wait_until="domcontentloaded")
        page.wait_for_timeout(3000)
        page.locator("button[name=submitFormButton]").first.click()
        page.wait_for_timeout(5000)
        dump(page, "meta1")
    browser.close()
