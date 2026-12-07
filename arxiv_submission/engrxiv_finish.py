"""Reorder authors, verify title, finish engrXiv submission 8018."""
import os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

os.environ["PYTHONUNBUFFERED"] = "1"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent
out = ROOT / "engrxiv_dbg"
REPO = ROOT.parent
email, password = (REPO / "pwd-arxiv.txt").read_text(encoding="utf-8").strip().splitlines()[:2]

TITLE = (
    "Techno-economic and carbon-intensity assessment of lignin-methanol oil "
    "production for marine fuel applications"
)

def dump(page, name):
    page.screenshot(path=str(out / f"{name}.png"), full_page=True)
    (out / f"{name}.html").write_text(page.content(), encoding="utf-8")
    (out / f"{name}.txt").write_text(page.inner_text("body")[:20000], encoding="utf-8")
    print(f"== {name} {page.url}")
    print(page.inner_text("body")[:4000])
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

    # Back to metadata via step 3 tab from confirmation or wizard
    page.goto("https://engrxiv.org/submission/wizard/2?submissionId=8018", wait_until="domcontentloaded")
    page.wait_for_timeout(2500)
    if page.locator("input[name='title[en_US]']").count() == 0:
        if page.locator("a:has-text('3. Enter Metadata')").count():
            page.locator("a:has-text('3. Enter Metadata')").click()
            page.wait_for_timeout(2500)
        if page.locator("input[name='title[en_US]']").count() == 0:
            page.locator("button[name=submitFormButton]").first.click()
            page.wait_for_timeout(3500)

    if page.locator("input[name='title[en_US]']").count():
        current = page.locator("input[name='title[en_US]']").input_value()
        print("TITLE_NOW:", current)
        if TITLE not in current:
            page.fill("input[name='title[en_US]']", TITLE)
            print("title refilled")
        abs_txt = page.evaluate(
            """() => {
                const ta = document.querySelector('textarea[name="abstract[en_US]"]');
                let t = ta ? ta.value : '';
                if (window.tinymce) {
                    for (const ed of tinymce.editors) t += ed.getContent();
                }
                return t;
            }"""
        )
        print("ABSTRACT_LEN", len(abs_txt), abs_txt[:120].replace("\n", " "))

    csrf = page.locator("input[name=csrfToken]").first.input_value()
    # Andrew 24227, Stuart 24230, Neal 24231, Aldo 24232
    result = page.evaluate(
        """async ({csrf}) => {
            const params = new URLSearchParams();
            params.append('csrfToken', csrf);
            for (const id of ['24230','24231','24232','24227']) params.append('row[]', id);
            const r = await fetch(
                'https://engrxiv.org/$$$call$$$/grid/users/author/author-grid/save-sequence?submissionId=8018&publicationId=10320',
                {method:'POST', headers:{'Content-Type':'application/x-www-form-urlencoded'}, body: params, credentials:'same-origin'}
            );
            const text = await r.text();
            return {status: r.status, text: text.slice(0, 500)};
        }""",
        {"csrf": csrf},
    )
    print("REORDER", result)

    page.reload()
    page.wait_for_timeout(3000)
    if page.locator("input[name='title[en_US]']").count() == 0:
        page.locator("button[name=submitFormButton]").first.click()
        page.wait_for_timeout(3500)
    dump(page, "ordered")

    # continue to confirmation if needed
    if "Finish Submission" not in page.inner_text("body"):
        page.locator("button[name=submitFormButton]").filter(has_text="Save and continue").last.click()
        page.wait_for_timeout(4000)
        if "Finish Submission" not in page.inner_text("body"):
            page.locator("button[name=submitFormButton]").filter(has_text="Save and continue").last.click()
            page.wait_for_timeout(4000)
    dump(page, "pre_finish")

    page.get_by_role("button", name="Finish Submission", exact=True).click()
    page.wait_for_timeout(6000)
    dump(page, "finished")
    browser.close()
