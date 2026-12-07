"""engrXiv wizard: complete Start step, dump Upload step."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

os.environ["PYTHONUNBUFFERED"] = "1"
ROOT = Path(__file__).resolve().parent
out = ROOT / "engrxiv_dbg"
COMMENT = (
    "Preprint of a manuscript submitted to Fuel (Elsevier). "
    "Supplementary information uploaded as a supporting file."
)

def dump(page, name):
    page.screenshot(path=str(out / f"{name}.png"), full_page=True)
    (out / f"{name}.txt").write_text(page.inner_text("body")[:12000], encoding="utf-8")
    (out / f"{name}.html").write_text(page.content(), encoding="utf-8")
    print(f"== {name} {page.url}")
    print(page.inner_text("body")[:1500])
    print("--- fields ---")
    for loc in page.locator("input, select, textarea, button").all()[:150]:
        try:
            info = loc.evaluate(
                """el => ({
                    tag: el.tagName, type: el.getAttribute('type'), name: el.getAttribute('name'),
                    id: el.id, text: (el.innerText || el.value || '').trim().slice(0, 80)
                })"""
            )
            if info["text"] or info["name"] or info["type"] in ("file", "checkbox", "submit"):
                print(info)
        except Exception:
            pass

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        storage_state=str(ROOT / "engrxiv_state.json"),
        viewport={"width": 1400, "height": 1000},
    )
    page = context.new_page()
    page.set_default_timeout(90000)
    page.goto("https://engrxiv.org/submission/wizard", wait_until="domcontentloaded")
    page.wait_for_timeout(3000)

    for cid in ["checklist-5", "checklist-6", "checklist-7", "checklist-9", "checklist-8",
                "userGroupId", "copyrightNoticeAgree", "privacyConsent"]:
        box = page.locator(f"#{cid}")
        if box.count() and not box.is_checked():
            box.check()

    page.evaluate(
        """(html) => {
            const ta = document.querySelector('textarea[name="commentsToEditor"]');
            if (ta) ta.value = html;
            if (window.tinymce) {
                const ed = tinymce.get(ta && ta.id) || tinymce.activeEditor;
                if (ed) ed.setContent(html);
            }
        }""",
        f"<p>{COMMENT}</p>",
    )

    dump(page, "wizard1_filled")
    page.locator("button[name=submitFormButton]").first.click()
    page.wait_for_timeout(6000)
    dump(page, "wizard2")
    context.storage_state(path=str(ROOT / "engrxiv_state.json"))
    # capture submission id from URL or page
    print("FINAL_URL", page.url)
    browser.close()
