"""Add Supplementary Material galley and upload SI PDF."""
import os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

os.environ["PYTHONUNBUFFERED"] = "1"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent
out = ROOT / "engrxiv_dbg"
REPO = ROOT.parent
email, password = (REPO / "pwd-arxiv.txt").read_text(encoding="utf-8").strip().splitlines()[:2]
SI = ROOT / "Scott_et_al_LiMO_SI.pdf"

def dump(page, name):
    page.screenshot(path=str(out / f"{name}.png"), full_page=True)
    (out / f"{name}.html").write_text(page.content(), encoding="utf-8")
    (out / f"{name}.txt").write_text(page.inner_text("body")[:15000], encoding="utf-8")
    print(f"== {name}")
    print(page.inner_text("body")[:2000])
    print("---")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1400, "height": 1000})
    page = context.new_page()
    page.set_default_timeout(90000)
    page.goto("https://engrxiv.org/index.php/engrxiv/login", wait_until="domcontentloaded")
    page.fill("#username", "andrewsmallbone")
    page.fill("#password", password)
    page.locator("button[type=submit], input[type=submit]").first.click()
    page.wait_for_timeout(2500)
    page.goto("https://engrxiv.org/submission/wizard/2?submissionId=8018", wait_until="domcontentloaded")
    page.wait_for_timeout(3500)

    # close leftover modal
    if page.locator("a.pkpModalCloseButton").count():
        page.locator("a.pkpModalCloseButton").last.click(force=True)
        page.wait_for_timeout(800)

    page.get_by_text("Add galley", exact=False).first.click()
    page.wait_for_selector("input[name=label]")
    page.fill("input[name=label]", "Supplementary Material")
    page.get_by_role("button", name="Save", exact=True).click()
    page.wait_for_selector("#genreId", timeout=20000)
    page.select_option("#genreId", "12")  # Other
    page.locator("input[type=file]").first.set_input_files(str(SI))
    page.wait_for_function("() => document.body.innerText.includes('Scott_et_al_LiMO_SI.pdf')", timeout=60000)
    dump(page, "si1")
    page.locator("#continueButton").click()
    page.wait_for_function("() => document.body.innerText.includes('Name the file')")
    dump(page, "si2")
    page.wait_for_timeout(1000)
    # fill any visible text inputs in the modal
    for inp in page.locator(".pkp_modal input[type=text], .pkpModalWrapper input[type=text]").all():
        try:
            val = inp.input_value()
            print("text input value:", val)
            if not val or val.endswith(".pdf"):
                inp.fill("Supplementary information")
        except Exception as e:
            print("inp err", e)
    page.locator("#continueButton").click()
    page.wait_for_timeout(2500)
    dump(page, "si3")
    if page.locator("#continueButton").count():
        page.locator("#continueButton").click()
        page.wait_for_timeout(3500)
    dump(page, "si4")
    browser.close()
