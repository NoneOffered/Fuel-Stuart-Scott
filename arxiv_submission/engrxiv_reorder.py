"""Fix author order on unpublished submission 8018."""
import os, sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright

os.environ["PYTHONUNBUFFERED"] = "1"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent
out = ROOT / "engrxiv_dbg"
REPO = ROOT.parent
email, password = (REPO / "pwd-arxiv.txt").read_text(encoding="utf-8").strip().splitlines()[:2]

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1400, "height": 1000})
    page = context.new_page()
    page.goto("https://engrxiv.org/index.php/engrxiv/login", wait_until="domcontentloaded")
    page.fill("#username", "andrewsmallbone")
    page.fill("#password", password)
    page.locator("button[type=submit], input[type=submit]").first.click()
    page.wait_for_timeout(2500)

    pub = page.evaluate(
        """async () => {
            const r = await fetch('https://engrxiv.org/api/v1/submissions/8018/publications/10320', {credentials:'same-origin', headers:{Accept:'application/json'}});
            return await r.json();
        }"""
    )
    print("PUB KEYS", list(pub.keys()))
    authors = pub.get("authors")
    print("AUTHORS", json.dumps(authors, indent=2)[:3000] if authors else None)

    page.goto("https://engrxiv.org/authorDashboard/submission/8018", wait_until="domcontentloaded")
    page.wait_for_timeout(3000)
    page.locator("#contributors-button").click()
    page.wait_for_timeout(2000)
    page.screenshot(path=str(out / "contrib.png"), full_page=True)
    print(page.inner_text("body")[:2000])

    csrf = page.evaluate(
        """() => {
            const m = document.cookie.match(/PKP-[^=]*=([^;]+)/);
            const inp = document.querySelector('input[name=csrfToken]');
            return {cookie: document.cookie.slice(0,300), inp: inp && inp.value, pkp: window.pkp && Object.keys(window.pkp)};
        }"""
    )
    print("CSRFINFO", csrf)

    # try several sequence payloads
    payloads = [
        {"row[24230]": "0", "row[24231]": "1", "row[24232]": "2", "row[24227]": "3"},
        None,  # special row[]
    ]
    for i, form in enumerate(payloads):
        res = page.evaluate(
            """async (form) => {
                const params = new URLSearchParams();
                if (form) {
                    for (const [k,v] of Object.entries(form)) params.append(k, v);
                } else {
                    for (const id of ['24230','24231','24232','24227']) params.append('row[]', id);
                }
                const csrfInp = document.querySelector('input[name=csrfToken]');
                if (csrfInp) params.append('csrfToken', csrfInp.value);
                const r = await fetch('https://engrxiv.org/$$$call$$$/grid/users/author/author-grid/save-sequence?submissionId=8018&publicationId=10320', {
                    method: 'POST', credentials:'same-origin',
                    headers: {'Content-Type':'application/x-www-form-urlencoded'},
                    body: params
                });
                return {status: r.status, text: (await r.text()).slice(0,400)};
            }""",
            form,
        )
        print("payload", i, res)

    pub2 = page.evaluate(
        """async () => (await (await fetch('https://engrxiv.org/api/v1/submissions/8018', {credentials:'same-origin', headers:{Accept:'application/json'}})).json()).publications[0].authorsString"""
    )
    print("AUTHORS_NOW", pub2)
    browser.close()
