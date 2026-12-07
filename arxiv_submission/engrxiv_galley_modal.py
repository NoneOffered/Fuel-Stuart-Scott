"""Open Add galley modal for submission 8018 and dump fields."""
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
    (out / f"{name}.txt").write_text(page.inner_text("body")[:15000], encoding="utf-8")
    (out / f"{name}.html").write_text(page.content(), encoding="utf-8")
    print(f"== {name} {page.url}")
    print(page.inner_text("body")[:2000])
    print("---")
    for loc in page.locator("input, select, textarea, button, a.pkp_button, .pkp_button, .submitFormButton").all()[:120]:
        try:
            info = loc.evaluate(
                """el => ({
                    tag: el.tagName, type: el.getAttribute('type'), name: el.getAttribute('name'),
                    id: el.id, cls: (el.className||'').toString().slice(0,60),
                    text: (el.innerText || el.value || '').trim().slice(0, 90)
                })"""
            )
            print(info)
        except Exception:
            pass

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1400, "height": 1000})
    page = context.new_page()
    page.set_default_timeout(60000)
    page.goto("https://engrxiv.org/index.php/engrxiv/login", wait_until="domcontentloaded")
    page.fill("#username", "andrewsmallbone")
    page.fill("#password", password)
    page.locator("button[type=submit], input[type=submit]").first.click()
    page.wait_for_timeout(2500)

    page.goto("https://engrxiv.org/submission/wizard/2?submissionId=8018", wait_until="domcontentloaded")
    page.wait_for_timeout(4000)
    dump(page, "w2_reopen")

    page.get_by_text("Add galley", exact=False).first.click()
    page.wait_for_timeout(4000)
    dump(page, "w2_modal")
    context.storage_state(path=str(ROOT / "engrxiv_state.json"))
    browser.close()
