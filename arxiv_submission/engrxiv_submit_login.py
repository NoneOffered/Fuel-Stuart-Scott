"""Log in to engrxiv.org and dump the submit wizard. Do not print the password."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

os.environ["PYTHONUNBUFFERED"] = "1"

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
email, password = (REPO / "pwd-arxiv.txt").read_text(encoding="utf-8").strip().splitlines()[:2]
out = ROOT / "engrxiv_dbg"
out.mkdir(exist_ok=True)

def dump(page, name):
    page.screenshot(path=str(out / f"{name}.png"), full_page=True)
    text = page.inner_text("body")[:8000]
    (out / f"{name}.txt").write_text(text, encoding="utf-8")
    print(f"== {name} {page.url}")
    print(f"title: {page.title()}")
    # compact clickable list
    for loc in page.locator("a, button, input[type=submit], input[type=button]").all()[:80]:
        try:
            t = (loc.inner_text() or loc.get_attribute("value") or "").strip().replace("\n", " ")[:80]
            href = loc.get_attribute("href") or ""
            if t or href:
                print(f"  [{t}] {href}")
        except Exception:
            pass

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1400, "height": 900})
    page = context.new_page()
    page.set_default_timeout(45000)

    page.goto("https://engrxiv.org/index.php/engrxiv/login", wait_until="domcontentloaded")
    page.wait_for_timeout(1500)
    dump(page, "login")

    page.fill("#username", "andrewsmallbone")
    page.fill("#password", password)
    page.locator("button[type=submit], input[type=submit]").first.click()
    page.wait_for_timeout(4000)
    dump(page, "after_login")
    body = page.inner_text("body").lower()
    if "invalid username or password" in body:
        print("username login failed; trying email")
        page.fill("#username", email)
        page.fill("#password", password)
        page.locator("button[type=submit], input[type=submit]").first.click()
        page.wait_for_timeout(4000)
        dump(page, "after_login_email")

    # cookies
    for a in page.locator("button, a").all():
        t = (a.inner_text() or "").strip().lower()
        if t in ("accept", "accept all", "i agree", "ok"):
            a.click()
            page.wait_for_timeout(500)
            break

    dump(page, "logged_in")
    # follow Submit if present
    if page.get_by_role("link", name="Submit").count():
        page.get_by_role("link", name="Submit").first.click()
        page.wait_for_timeout(3000)
        dump(page, "submit")
    else:
        page.goto("https://engrxiv.org/index.php/engrxiv/submission/wizard", wait_until="domcontentloaded")
        page.wait_for_timeout(3000)
        dump(page, "wizard")

    context.storage_state(path=str(ROOT / "engrxiv_state.json"))
    print("LOGIN_OK" if "log out" in page.inner_text("body").lower() or "logout" in page.inner_text("body").lower() else "LOGIN_UNCLEAR")
    browser.close()
