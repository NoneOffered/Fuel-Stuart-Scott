from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(r"C:\Users\User\OneDrive - Durham University\Documents\GitHub\Fuel-Stuart-Scott")
out = ROOT / "arxiv_submission"
creds = (ROOT / "pwd-arxiv.txt").read_text(encoding="utf-8").strip().splitlines()
email, password = creds[0].strip(), creds[1].strip()
state = out / "osf_state.json"


def dump(page, name, n=2500):
    page.screenshot(path=str(out / f"{name}.png"), full_page=True)
    print("==", name, page.url)
    try:
        print(page.inner_text("body")[:n])
    except Exception as e:
        print("body fail", e)


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        viewport={"width": 1400, "height": 900},
        storage_state=str(state) if state.exists() else None,
    )
    page = context.new_page()
    page.goto("https://osf.io/dashboard/", wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(3000)
    acc = page.query_selector("button:has-text('Accept')")
    if acc:
        acc.click()
        page.wait_for_timeout(500)
    dump(page, "flow0")

    # If not logged in, login
    if "Log out" not in (page.inner_text("body") or ""):
        page.goto("https://accounts.osf.io/login?service=https://osf.io/dashboard/", wait_until="domcontentloaded", timeout=60000)
        page.fill("#username", email)
        page.fill("#password", password)
        page.click("button[type=submit]")
        page.wait_for_timeout(8000)
        dump(page, "flow_login")

    # Click Add Preprint from dashboard
    add = page.query_selector("text=Add Preprint")
    if add:
        add.click()
        page.wait_for_timeout(5000)
    else:
        page.goto("https://osf.io/preprints/submit", wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(4000)
    dump(page, "flow1")

    # Collect links related to submit/add
    for a in page.query_selector_all("a, button"):
        t = (a.inner_text() or "").strip()
        if any(k in t.lower() for k in ["add", "submit", "preprint", "continue", "engr", "osf"]):
            print("CLICKABLE", t[:100], a.get_attribute("href"))

    context.storage_state(path=str(state))
    browser.close()
