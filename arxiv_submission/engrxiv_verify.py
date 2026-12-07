"""Verify stored authors, license, and submission status."""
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
    data = page.evaluate(
        """async () => {
            const r = await fetch('https://engrxiv.org/api/v1/submissions/8018', {credentials:'same-origin', headers:{Accept:'application/json'}});
            return {status: r.status, json: await r.json()};
        }"""
    )
    print("status", data["status"])
    sub = data["json"]
    pub = sub.get("publications") or sub.get("currentPublication") or {}
    # publications might be list
    pubs = sub.get("publications", [])
    if isinstance(pubs, list) and pubs:
        pub = pubs[0]
    authors = pub.get("authors", [])
    print("TITLE", pub.get("title"))
    print("LICENSE", pub.get("licenseUrl"), pub.get("copyrightHolder"), pub.get("copyrightYear"))
    print("STATUS", sub.get("statusLabel"), sub.get("status"), pub.get("status"))
    print("DATE_SUBMITTED", sub.get("dateSubmitted"))
    for a in authors:
        print("AUTHOR", a.get("seq"), a.get("givenName"), a.get("familyName"), a.get("email"), a.get("affiliation"), a.get("orcid"), a.get("primaryContact"))
    keywords = pub.get("keywords") or pub.get("subjects")
    print("KEYWORDS", keywords)
    print("DISCIPLINES", pub.get("disciplines") or pub.get("subjects"))
    galleys = pub.get("galleys", [])
    for g in galleys:
        print("GALLEY", g.get("label"), g.get("urlPublished"), g.get("file", {}).get("name") if isinstance(g.get("file"), dict) else g.get("urlRemote"))
    (ROOT / "engrxiv_dbg" / "submission8018.json").write_text(json.dumps(sub, indent=2)[:50000], encoding="utf-8")
    browser.close()
