from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(r"C:\Users\User\OneDrive - Durham University\Documents\GitHub\Fuel-Stuart-Scott")
out = ROOT / "arxiv_submission"
creds = (ROOT / "pwd-arxiv.txt").read_text(encoding="utf-8").strip().splitlines()
email, password = creds[0].strip(), creds[1].strip()


def dump(page, name, n=2000):
    page.screenshot(path=str(out / f"{name}.png"), full_page=True)
    print("==", name, page.url)
    try:
        print(page.inner_text("body")[:n])
    except Exception as e:
        print("body fail", e)


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1400, "height": 900})
    page = context.new_page()

    page.goto("https://osf.io/", wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(2000)
    acc = page.query_selector("button:has-text('Accept')")
    if acc:
        acc.click()
        page.wait_for_timeout(1000)

    page.goto("https://accounts.osf.io/login?service=https://osf.io/", wait_until="domcontentloaded", timeout=60000)
    page.fill("#username", email)
    page.fill("#password", password)
    page.click("button[type=submit]")
    page.wait_for_timeout(8000)
    dump(page, "osf1")

    # if still a ticket URL, reload once
    if "ticket=" in page.url:
        page.wait_for_timeout(5000)
        dump(page, "osf1b")

    # try dashboard routes
    for url, name in [
        ("https://osf.io/dashboard/", "dash"),
        ("https://osf.io/me/", "me"),
        ("https://osf.io/preprints/discover", "discover"),
        ("https://osf.io/preprints/engrxiv", "engrxiv"),
        ("https://osf.io/preprints/", "preprints"),
    ]:
        page.goto(url, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(4000)
        dump(page, name)

    context.storage_state(path=str(out / "osf_state.json"))
    browser.close()
