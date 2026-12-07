"""Set author order and move ORCID onto Andrew Smallbone."""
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
    context = browser.new_context()
    page = context.new_page()
    page.goto("https://engrxiv.org/index.php/engrxiv/login", wait_until="domcontentloaded")
    page.fill("#username", "andrewsmallbone")
    page.fill("#password", password)
    page.locator("button[type=submit], input[type=submit]").first.click()
    page.wait_for_timeout(2500)
    page.goto("https://engrxiv.org/authorDashboard/submission/8018", wait_until="domcontentloaded")
    page.wait_for_timeout(3000)

    out = page.evaluate(
        """async () => {
            const csrf = pkp.currentUser.csrfToken;
            const headers = {
                'Accept': 'application/json',
                'Content-Type': 'application/json',
                'X-Csrf-Token': csrf,
                'X-Requested-With': 'XMLHttpRequest'
            };
            const pub = await (await fetch('https://engrxiv.org/api/v1/submissions/8018/publications/10320', {credentials:'same-origin', headers})).json();
            const authors = pub.authors;
            const byId = Object.fromEntries(authors.map(a => [a.id, a]));
            const order = [
                [24230, 0, ''],
                [24231, 1, ''],
                [24232, 2, ''],
                [24227, 3, 'https://orcid.org/0000-0001-7843-8967'],
            ];
            const results = [];
            for (const [id, seq, orcid] of order) {
                const a = {...byId[id], seq, orcid};
                const r = await fetch('https://engrxiv.org/api/v1/submissions/8018/publications/10320/authors/' + id, {
                    method: 'PUT', credentials:'same-origin', headers, body: JSON.stringify(a)
                });
                results.push({id, status: r.status, text: (await r.text()).slice(0, 350)});
            }
            const pub2 = await (await fetch('https://engrxiv.org/api/v1/submissions/8018/publications/10320', {credentials:'same-origin', headers:{Accept:'application/json'}})).json();
            return {
                results,
                authorsString: pub2.authorsString,
                authors: pub2.authors.map(a => ({id:a.id, seq:a.seq, given:a.givenName, family:a.familyName, orcid:a.orcid})),
                keywords: pub2.keywords,
                disciplines: pub2.disciplines,
                licenseUrl: pub2.licenseUrl
            };
        }"""
    )
    print(json.dumps(out, indent=2)[:5000])
    browser.close()
