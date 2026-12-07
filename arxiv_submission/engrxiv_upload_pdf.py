"""Upload preprint PDF via Change File on the PDF galley."""
import os, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

os.environ["PYTHONUNBUFFERED"] = "1"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent
out = ROOT / "engrxiv_dbg"
REPO = ROOT.parent
email, password = (REPO / "pwd-arxiv.txt").read_text(encoding="utf-8").strip().splitlines()[:2]
PDF = ROOT / "Scott_et_al_LiMO_preprint.pdf"

def dump(page, name):
    page.screenshot(path=str(out / f"{name}.png"), full_page=True)
    (out / f"{name}.txt").write_text(page.inner_text("body")[:15000], encoding="utf-8")
    print(f"== {name}")
    print(page.inner_text("body")[:2200])
    print("---")

def login(page):
    page.goto("https://engrxiv.org/index.php/engrxiv/login", wait_until="domcontentloaded")
    page.fill("#username", "andrewsmallbone")
    page.fill("#password", password)
    page.locator("button[type=submit], input[type=submit]").first.click()
    page.wait_for_timeout(2500)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1400, "height": 1000})
    page = context.new_page()
    page.set_default_timeout(60000)
    login(page)
    page.goto("https://engrxiv.org/submission/wizard/2?submissionId=8018", wait_until="domcontentloaded")
    page.wait_for_timeout(3500)

    page.locator("a.show_extras").first.click(force=True)
    page.wait_for_timeout(500)
    page.locator("a.pkp_linkaction_addFile").first.click(force=True)
    page.wait_for_selector("#genreId")
    page.select_option("#genreId", "1")
    page.locator("input[type=file]").first.set_input_files(str(PDF))
    for i in range(60):
        body = page.inner_text("body")
        if "Scott_et_al" in body or ".pdf" in body.lower():
            print("filename visible", i)
            break
        time.sleep(0.5)
    dump(page, "w2_file_chosen")
    page.locator("#continueButton").click()
    page.wait_for_timeout(4000)
    dump(page, "w2_review")
    if page.locator("#continueButton").count():
        page.locator("#continueButton").click()
        page.wait_for_timeout(4000)
        dump(page, "w2_confirm")
    if page.locator("#continueButton").count():
        page.locator("#continueButton").click()
        page.wait_for_timeout(4000)
    dump(page, "w2_after_pdf")
    browser.close()
