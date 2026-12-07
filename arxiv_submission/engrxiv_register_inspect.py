"""Inspect engrxiv.org registration form."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
out = ROOT / "engrxiv_dbg"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.set_default_timeout(45000)
    page.goto("https://engrxiv.org/index.php/engrxiv/user/register", wait_until="domcontentloaded")
    page.wait_for_timeout(2500)
    print("url", page.url)
    print("title", page.title())
    page.screenshot(path=str(out / "register.png"), full_page=True)
    (out / "register.txt").write_text(page.inner_text("body")[:6000], encoding="utf-8")
    html = page.content()
    (out / "register.html").write_text(html, encoding="utf-8")
    # list inputs
    for loc in page.locator("input, select, textarea, iframe, button").all():
        try:
            tag = loc.evaluate("el => el.tagName + ' type=' + (el.getAttribute('type')||'') + ' name=' + (el.getAttribute('name')||'') + ' id=' + (el.id||'') + ' class=' + (el.className||'')[:80]")
            print(tag)
        except Exception as e:
            print("el err", e)
    iframes = page.locator("iframe").all()
    print("iframes", len(iframes))
    for fr in iframes:
        print(" src", fr.get_attribute("src"), " title", fr.get_attribute("title"))
    browser.close()
