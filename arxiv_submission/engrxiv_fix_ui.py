"""Fix author order in the Contributors grid UI; move ORCID to Andrew."""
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
    print(f"== {name}")
    print(page.inner_text("body")[:1800])

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1400, "height": 1100})
    page = context.new_page()
    page.set_default_timeout(45000)
    page.goto("https://engrxiv.org/index.php/engrxiv/login", wait_until="domcontentloaded")
    page.fill("#username", "andrewsmallbone")
    page.fill("#password", password)
    page.locator("button[type=submit], input[type=submit]").first.click()
    page.wait_for_timeout(2500)
    page.goto("https://engrxiv.org/authorDashboard/submission/8018", wait_until="domcontentloaded")
    page.wait_for_timeout(3500)
    page.locator("#contributors-button").click()
    page.wait_for_timeout(2000)

    # Order: Stuart, Neal, Aldo, Andrew
    page.locator("a.pkp_linkaction_orderItems").first.click(force=True)
    page.wait_for_timeout(1000)
    moved = page.evaluate(
        """() => {
            const table = document.querySelector('[id*="authorgrid"] table');
            if (!table) return 'no table';
            const tbody = table.querySelector('tbody') || table;
            const rows = Array.from(tbody.querySelectorAll('tr')).filter(tr => tr.id || tr.querySelector('[id*="row-"]'));
            const ids = rows.map(r => r.id || r.outerHTML.slice(0,80));
            function rowFor(authorId) {
                return document.querySelector('[id*="row-' + authorId + '"]')
                    ? document.querySelector('[id*="row-' + authorId + '"]').closest('tr')
                    : null;
            }
            const order = [24230, 24231, 24232, 24227];
            for (const id of order) {
                const tr = rowFor(id);
                if (tr) tbody.appendChild(tr);
            }
            return {before: ids, after: Array.from(tbody.querySelectorAll('tr')).map(r => r.id)};
        }"""
    )
    print("MOVED", moved)
    if page.locator("#grid-users-author-authorgrid-saveButton, a.saveButton").count():
        page.locator("#grid-users-author-authorgrid-saveButton, a.saveButton").first.click(force=True)
        page.wait_for_timeout(2000)
    dump(page, "after_order")

    def edit_author(author_id, orcid):
        page.locator(f"a[href*='authorId={author_id}'][class*='editAuthor']").first.click(force=True)
        page.wait_for_selector("input[name='givenName[en_US]']")
        page.evaluate(
            """(orcid) => {
                const el = document.querySelector('input[name=orcid]');
                if (el) el.value = orcid;
            }""",
            orcid,
        )
        page.get_by_role("button", name="Save", exact=True).click()
        page.wait_for_timeout(2000)
        if page.locator("a.pkpModalCloseButton").count():
            page.locator("a.pkpModalCloseButton").last.click(force=True)
            page.wait_for_timeout(500)

    edit_author(24232, "")  # Aldo: clear
    edit_author(24227, "https://orcid.org/0000-0001-7843-8967")
    dump(page, "after_orcid")

    authors = page.evaluate(
        """async () => {
            const pub = await (await fetch('https://engrxiv.org/api/v1/submissions/8018/publications/10320', {credentials:'same-origin', headers:{Accept:'application/json'}})).json();
            return {
                authorsString: pub.authorsString,
                authors: pub.authors.map(a => ({id:a.id, seq:a.seq, name: a.givenName.en_US + ' ' + a.familyName.en_US, orcid:a.orcid}))
            };
        }"""
    )
    print("FINAL", authors)
    browser.close()
