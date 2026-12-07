"""Fill engrxiv.org registration; wait for human reCAPTCHA in a visible window."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
email, password = (REPO / "pwd-arxiv.txt").read_text(encoding="utf-8").strip().splitlines()[:2]
out = ROOT / "engrxiv_dbg"
out.mkdir(exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False, args=["--start-maximized"])
    context = browser.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    page.set_default_timeout(45000)
    page.goto("https://engrxiv.org/index.php/engrxiv/user/register", wait_until="domcontentloaded")
    page.wait_for_timeout(1500)

    page.fill("#givenName", "Andrew")
    page.fill("#familyName", "Smallbone")
    page.fill("#affiliation", "Durham University")
    page.select_option("#country", "GB")
    page.fill("#email", email)
    page.fill("#username", "andrewsmallbone")
    page.fill("#password", password)
    page.fill("#password2", password)
    page.check('input[name="privacyConsent"]')
    # leave honeypot formConfirmOptions unchecked

    page.locator(".g-recaptcha").first.scroll_into_view_if_needed()
    page.screenshot(path=str(out / "register_filled.png"), full_page=True)
    print("WAITING FOR CAPTCHA")
    print("A Chromium window is open on engrxiv.org Register.")
    print("Tick 'I'm not a robot', complete the challenge if shown, then click Register.")

    try:
        page.wait_for_function(
            """() => {
                const u = location.href.toLowerCase();
                return !u.includes('/register') || document.body.innerText.includes('check your email')
                    || document.body.innerText.includes('validate your email')
                    || document.body.innerText.includes('registration complete')
                    || document.body.innerText.includes('already been registered')
                    || document.body.innerText.includes('username is already');
            }""",
            timeout=8 * 60 * 1000,
        )
    except Exception as e:
        print("WAIT_TIMEOUT", type(e).__name__)

    print("url", page.url)
    print("title", page.title())
    body = page.inner_text("body")[:4000]
    print("BODY_START")
    print(body)
    print("BODY_END")
    page.screenshot(path=str(out / "register_result.png"), full_page=True)
    (out / "register_result.txt").write_text(body, encoding="utf-8")
    context.storage_state(path=str(ROOT / "engrxiv_state.json"))
    browser.close()
    print("DONE")
