"""Confirm and finish engrXiv submission 8018."""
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
    print(page.inner_text("body")[:5000])
    print("---")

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
    page.goto("https://engrxiv.org/submission/wizard/2?submissionId=8018", wait_until="domcontentloaded")
    page.wait_for_timeout(3500)
    dump(page, "before_ok")

    # If confirm already showing, click OK
    if page.get_by_role("button", name="OK", exact=True).count():
        page.get_by_role("button", name="OK", exact=True).click()
        page.wait_for_timeout(5000)
        dump(page, "after_ok")
    else:
        # Click Finish Submission and accept the confirm modal
        btn = page.locator("button[name=submitFormButton]").filter(has_text="Finish Submission")
        if btn.count():
            page.once("dialog", lambda d: d.accept())
            btn.first.click(force=True)
            page.wait_for_timeout(2000)
            if page.get_by_role("button", name="OK", exact=True).count():
                page.get_by_role("button", name="OK", exact=True).click()
            page.wait_for_timeout(5000)
        dump(page, "after_finish")

    dump(page, "final")
    # also submissions list
    page.goto("https://engrxiv.org/submissions", wait_until="domcontentloaded")
    page.wait_for_timeout(3000)
    dump(page, "submissions")
    browser.close()
