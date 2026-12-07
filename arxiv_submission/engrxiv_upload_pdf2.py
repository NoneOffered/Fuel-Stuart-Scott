"""Inspect PDF galley; finish upload wizard with explicit waits."""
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
    (out / f"{name}.html").write_text(page.content(), encoding="utf-8")
    (out / f"{name}.txt").write_text(page.inner_text("body")[:15000], encoding="utf-8")
    print(f"== {name}")
    print(page.inner_text("body")[:1800])
    print("---")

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
    page.wait_for_timeout(3500)

    page.locator("a.show_extras").first.click(force=True)
    page.wait_for_timeout(400)
    page.locator("a.pkp_linkaction_editGalley").first.click(force=True)
    page.wait_for_timeout(3500)
    dump(page, "w2_edit_galley")

    # If upload wizard needed, close this and open Change File
    body = page.inner_text("body")
    has_file = ".pdf" in body.lower() and "Scott" in body
    print("HAS_FILE_IN_EDIT", has_file)

    # close modal if open
    if page.locator("text=Close Panel").count():
        page.keyboard.press("Escape")
        page.wait_for_timeout(800)

    if not has_file:
        page.locator("a.show_extras").first.click(force=True)
        page.wait_for_timeout(400)
        page.locator("a.pkp_linkaction_addFile").first.click(force=True)
        page.wait_for_selector("#genreId")
        page.select_option("#genreId", "1")
        page.locator("input[type=file]").first.set_input_files(str(PDF))
        page.wait_for_function("() => document.body.innerText.includes('Scott_et_al_LiMO_preprint.pdf')")
        dump(page, "up1")
        page.locator("#continueButton").click()
        page.wait_for_function("() => document.body.innerText.includes('Name the file')")
        dump(page, "up2")
        # fill name
        named = page.locator("input[type=text]").filter(has=page.locator("xpath=.."))
        # try common name fields
        for sel in ["input[name='name[en_US]']", "input[name=name]", "input.field.text"]:
            if page.locator(sel).count():
                page.locator(sel).last.fill("Preprint")
                print("filled", sel)
                break
        page.locator("#continueButton").click()
        page.wait_for_timeout(3000)
        dump(page, "up3")
        if "Confirm" in page.inner_text("body"):
            page.locator("#continueButton").click()
            page.wait_for_timeout(4000)
        dump(page, "up4")

    browser.close()
