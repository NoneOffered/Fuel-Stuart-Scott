"""Click Proceed to post and complete publication of submission 8018."""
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
    (out / f"{name}.txt").write_text(page.inner_text("body")[:25000], encoding="utf-8")
    print(f"== {name} {page.url}")
    print(page.inner_text("body")[:4000])
    print("---LINKS---")
    for loc in page.locator("a, button").all()[:80]:
        try:
            t = (loc.inner_text() or "").strip().replace("\n", " ")[:90]
            href = loc.get_attribute("href") or ""
            if t:
                print(f"  [{t}] {href}")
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

    page.goto("https://engrxiv.org/submission/wizard/2?submissionId=8018", wait_until="domcontentloaded")
    page.wait_for_timeout(3000)
    dump(page, "post0")
    if page.get_by_text("Proceed to post", exact=False).count():
        page.get_by_text("Proceed to post", exact=False).first.click()
        page.wait_for_timeout(4000)
        dump(page, "post1")

    # workflow / production
    for url in [
        "https://engrxiv.org/workflow/index/8018/5",
        "https://engrxiv.org/workflow/access/8018",
        "https://engrxiv.org/submission/wizard/5?submissionId=8018",
    ]:
        page.goto(url, wait_until="domcontentloaded")
        page.wait_for_timeout(2500)
        print("TRY", url, page.url)
        dump(page, "wf_" + url.split("/")[-1][:20])

    page.goto("https://engrxiv.org/submissions", wait_until="domcontentloaded")
    page.wait_for_timeout(2500)
    if page.get_by_text("View", exact=True).count():
        page.get_by_text("View", exact=True).first.click()
        page.wait_for_timeout(4000)
        dump(page, "view_sub")
    browser.close()
