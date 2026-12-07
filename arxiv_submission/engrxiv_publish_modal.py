"""Open the OPS publish modal for submission 8018."""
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
    print(page.inner_text("body")[:4000])
    print("---")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1600, "height": 1200})
    page = context.new_page()
    page.set_default_timeout(60000)
    page.goto("https://engrxiv.org/index.php/engrxiv/login", wait_until="domcontentloaded")
    page.fill("#username", "andrewsmallbone")
    page.fill("#password", password)
    page.locator("button[type=submit], input[type=submit]").first.click()
    page.wait_for_timeout(2500)
    page.goto("https://engrxiv.org/authorDashboard/submission/8018", wait_until="domcontentloaded")
    page.wait_for_timeout(4000)
    dump(page, "dash")
    # any Post button in Vue
    print("buttons:")
    for b in page.locator("button").all():
        t = (b.inner_text() or "").strip()
        if t:
            print(" ", t[:80], "disabled" if b.is_disabled() else "en")
    url = "https://engrxiv.org/$$$call$$$/modals/publish/o-p-s-publish/publish?submissionId=8018&publicationId=10320"
    html = page.evaluate(
        """async (url) => {
            const r = await fetch(url, {credentials:'same-origin'});
            return {status: r.status, text: await r.text()};
        }""",
        url,
    )
    print("MODAL status", html["status"], "len", len(html["text"]))
    (out / "publish_modal.html").write_text(html["text"], encoding="utf-8")
    print(html["text"][:2500])
    browser.close()
