"""Fix ORCID (Andrew, not Aldo) and author sequence via PKP API."""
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
    info = page.evaluate(
        """() => ({
            user: window.pkp && pkp.currentUser,
            constKeys: window.pkp && pkp.const && Object.keys(pkp.const),
            csrf: (window.pkp && (pkp.currentUser && (pkp.currentUser.csrfToken || pkp.currentUser.csrf))) || null
        })"""
    )
    print(json.dumps(info, default=str)[:2500])

    csrf = page.evaluate(
        """() => {
            if (pkp.currentUser && pkp.currentUser.csrfToken) return pkp.currentUser.csrfToken;
            const el = document.querySelector('#app');
            return (pkp.registry && pkp.registry._instances && Object.keys(pkp.registry._instances)) || [];
        }"""
    )
    print("csrf", csrf)

    # try API with csrf from cookie set after login - inspect response headers
    result = page.evaluate(
        """async () => {
            const token = (pkp.currentUser && (pkp.currentUser.csrfToken || pkp.currentUser.csrfToken)) || '';
            const headers = {'Accept':'application/json','Content-Type':'application/json','X-Csrf-Token': token, 'X-Requested-With':'XMLHttpRequest'};
            async function put(id, body) {
                const r = await fetch('https://engrxiv.org/api/v1/submissions/8018/publications/10320/authors/' + id, {
                    method: 'PUT', credentials:'same-origin', headers, body: JSON.stringify(body)
                });
                return {status: r.status, text: (await r.text()).slice(0,400)};
            }
            // get csrf from a GET that might set it
            const g = await fetch('https://engrxiv.org/api/v1/submissions/8018/publications/10320', {credentials:'same-origin', headers:{Accept:'application/json'}});
            const csrfHeader = g.headers.get('X-Csrf-Token') || g.headers.get('x-csrf-token');
            const pub = await g.json();
            return {csrfHeader, cookies: document.cookie, author0: pub.authors[0].familyName, csrfUser: token};
        }"""
    )
    print(result)
    browser.close()
