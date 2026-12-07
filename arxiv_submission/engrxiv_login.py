"""Try engrxiv.org login with credentials from pwd-arxiv.txt. Do not print the password."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
email, password = (REPO / "pwd-arxiv.txt").read_text(encoding="utf-8").strip().splitlines()[:2]
out = ROOT / "engrxiv_dbg"
out.mkdir(exist_ok=True)

URLS = [
    "https://engrxiv.org/index.php/engrxiv/login",
    "https://engrxiv.org/user/login",
    "https://engrxiv.org/login",
]

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.set_default_timeout(45000)

    for i, url in enumerate(URLS):
        try:
            resp = page.goto(url, wait_until="domcontentloaded")
            page.wait_for_timeout(2000)
            status = resp.status if resp else None
            print(f"URL {url} status={status} final={page.url}")
            print("title:", page.title())
            page.screenshot(path=str(out / f"login{i}.png"), full_page=True)
            (out / f"login{i}.txt").write_text(page.inner_text("body")[:4000], encoding="utf-8")
            if status and status < 400 and "not found" not in page.title().lower():
                break
        except Exception as e:
            print(f"fail {url}: {e}")

    # Fill login if form present
    user_sel = 'input[name="username"], input[name="email"], input#username, input#email'
    pass_sel = 'input[name="password"], input#password, input[type="password"]'
    if page.locator(pass_sel).count():
        # try email first
        page.locator(user_sel).first.fill(email)
        page.locator(pass_sel).first.fill(password)
        page.locator('button[type="submit"], input[type="submit"]').first.click()
        page.wait_for_timeout(4000)
        print("after email login:", page.url)
        print("title:", page.title())
        page.screenshot(path=str(out / "after_email.png"), full_page=True)
        (out / "after_email.txt").write_text(page.inner_text("body")[:4000], encoding="utf-8")

        # if still on login, try username
        body = page.inner_text("body").lower()
        if "invalid" in body or "login" in page.url.lower() or page.locator(pass_sel).count():
            page.locator(user_sel).first.fill("andrewsmallbone")
            page.locator(pass_sel).first.fill(password)
            page.locator('button[type="submit"], input[type="submit"]').first.click()
            page.wait_for_timeout(4000)
            print("after username login:", page.url)
            print("title:", page.title())
            page.screenshot(path=str(out / "after_user.png"), full_page=True)
            (out / "after_user.txt").write_text(page.inner_text("body")[:4000], encoding="utf-8")
    else:
        print("no password field found")

    browser.close()
