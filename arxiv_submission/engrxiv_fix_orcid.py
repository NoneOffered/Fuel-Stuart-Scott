"""Confirm author order; expand row extras to fix ORCID."""
import os, sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright

os.environ["PYTHONUNBUFFERED"] = "1"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
email, password = (REPO / "pwd-arxiv.txt").read_text(encoding="utf-8").strip().splitlines()[:2]

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1400, "height": 1100})
    page = context.new_page()
    page.goto("https://engrxiv.org/index.php/engrxiv/login", wait_until="domcontentloaded")
    page.fill("#username", "andrewsmallbone")
    page.fill("#password", password)
    page.locator("button[type=submit], input[type=submit]").first.click()
    page.wait_for_timeout(2500)
    page.goto("https://engrxiv.org/authorDashboard/submission/8018", wait_until="domcontentloaded")
    page.wait_for_timeout(3500)
    page.locator("#contributors-button").click()
    page.wait_for_timeout(1500)

    def edit(author_id, orcid):
        row = page.locator(f"[id*='row-{author_id}']").first
        row.locator("a.show_extras").click(force=True)
        page.wait_for_timeout(400)
        page.evaluate(
            """(id) => {
                const a = document.querySelector("a[href*='authorId=" + id + "'][class*='editAuthor']");
                if (a) a.click();
            }""",
            str(author_id),
        )
        page.wait_for_selector("input[name='givenName[en_US]']")
        page.evaluate(
            """(orcid) => { const el = document.querySelector('input[name=orcid]'); if (el) el.value = orcid; }""",
            orcid,
        )
        page.get_by_role("button", name="Save", exact=True).click()
        page.wait_for_timeout(2000)

    edit(24232, "")
    edit(24227, "https://orcid.org/0000-0001-7843-8967")

    authors = page.evaluate(
        """async () => {
            const pub = await (await fetch('https://engrxiv.org/api/v1/submissions/8018/publications/10320', {credentials:'same-origin', headers:{Accept:'application/json'}})).json();
            return {
                authorsString: pub.authorsString,
                authors: pub.authors.map(a => ({id:a.id, seq:a.seq, name: a.givenName.en_US + ' ' + a.familyName.en_US, orcid:a.orcid}))
            };
        }"""
    )
    print(json.dumps(authors, indent=2))
    browser.close()
