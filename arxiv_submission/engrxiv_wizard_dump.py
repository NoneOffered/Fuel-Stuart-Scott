"""Dump engrXiv submission wizard steps and form fields."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

os.environ["PYTHONUNBUFFERED"] = "1"
ROOT = Path(__file__).resolve().parent
out = ROOT / "engrxiv_dbg"

def dump(page, name):
    page.screenshot(path=str(out / f"{name}.png"), full_page=True)
    (out / f"{name}.txt").write_text(page.inner_text("body")[:12000], encoding="utf-8")
    (out / f"{name}.html").write_text(page.content(), encoding="utf-8")
    print(f"== {name} {page.url} | {page.title()}")
    for loc in page.locator("input, select, textarea, button, a.pkp_button, .pkp_button").all()[:120]:
        try:
            info = loc.evaluate(
                """el => ({
                    tag: el.tagName,
                    type: el.getAttribute('type'),
                    name: el.getAttribute('name'),
                    id: el.id,
                    role: el.getAttribute('role'),
                    text: (el.innerText || el.value || '').trim().slice(0, 90),
                    aria: el.getAttribute('aria-label')
                })"""
            )
            print(info)
        except Exception:
            pass

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(storage_state=str(ROOT / "engrxiv_state.json"), viewport={"width": 1400, "height": 1000})
    page = context.new_page()
    page.set_default_timeout(60000)
    page.goto("https://engrxiv.org/submission/wizard", wait_until="domcontentloaded")
    page.wait_for_timeout(4000)
    dump(page, "wizard0")
    browser.close()
