"""Add coauthors, refill metadata, save and continue to confirmation."""
import os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

os.environ["PYTHONUNBUFFERED"] = "1"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent
out = ROOT / "engrxiv_dbg"
REPO = ROOT.parent
email, password = (REPO / "pwd-arxiv.txt").read_text(encoding="utf-8").strip().splitlines()[:2]

TITLE = (
    "Techno-economic and carbon-intensity assessment of lignin-methanol oil "
    "production for marine fuel applications"
)
ABSTRACT = (
    "Maritime fuel decarbonisation requires alternatives compatible with emerging methanol "
    "bunkering infrastructure, yet few lignin-derived routes have been assessed at process "
    "scale under transparent economic and carbon-intensity metrics. This study evaluates "
    "lignin-methanol oil (LiMO) - a blend of crude lignin oil from mild thermolytic solvolysis "
    "with methanol - as a methanol-compatible marine fuel pathway. A chemical process flowsheet "
    "model was developed for production of 25 wt% LiMO at 200 C, with techno-economic analysis "
    "across technical lignin (Protobind) and pseudo-waste lignin scenarios at pilot and "
    "commercial scale. Minimum selling price (MSP), carbon intensity and energy return on "
    "investment (EROI) were quantified under UK cost and emission-factor assumptions. MSP was "
    "estimated at GBP 15-21/GJ and carbon intensity at 94-105 kgCO2e/GJ; methanol dominated "
    "both cost and emissions because it serves as solvent and major fuel component. Tenfold "
    "scale-up reduced MSP by only GBP 0.37-0.65/GJ, reflecting OPEX dominance by methanol and "
    "feedstock. Waste lignin improved EROI toward unity (maximum 1.04), but most scenarios "
    "remained below net energy breakeven. LiMO is technically viable but should be framed as a "
    "methanol-enhancing or biomethanol-extending blend rather than a standalone low-carbon fuel. "
    "Meaningful improvement requires higher solvolysis yield, heat integration, char valorisation "
    "and access to low-carbon methanol and heat."
)
KEYWORDS = [
    "Lignin valorisation", "Lignin-methanol oil", "Marine fuel",
    "Techno-economic analysis", "Methanol", "Carbon intensity",
]
DISCIPLINES = ["Chemical Engineering", "Mechanical Engineering"]
AUTHORS = [
    {
        "given": "Stuart", "family": "Scott",
        "email": "stuartsscott@outlook.com",
        "affiliation": "Department of Engineering, Durham University, Durham, UK",
        "country": "GB",
    },
    {
        "given": "Neal", "family": "Morgan",
        "email": "N.Morgan@shell.com",
        "affiliation": "Advanced Feedstock Management, Shell Projects and Technology, London, UK",
        "country": "GB",
    },
    {
        "given": "Aldo", "family": "Caiazzo",
        "email": "Aldo.Caiazzo@shell.com",
        "affiliation": "Energy Transition Campus Amsterdam, Shell Global Solutions International B.V., Amsterdam, The Netherlands",
        "country": "NL",
    },
]

def dump(page, name):
    page.screenshot(path=str(out / f"{name}.png"), full_page=True)
    (out / f"{name}.html").write_text(page.content(), encoding="utf-8")
    (out / f"{name}.txt").write_text(page.inner_text("body")[:20000], encoding="utf-8")
    print(f"== {name}")
    print(page.inner_text("body")[:2500])
    print("---")

def close_modal(page):
    if page.locator("a.pkpModalCloseButton").count():
        page.locator("a.pkpModalCloseButton").last.click(force=True)
        page.wait_for_timeout(600)

def goto_metadata(page):
    page.goto("https://engrxiv.org/submission/wizard/2?submissionId=8018", wait_until="domcontentloaded")
    page.wait_for_timeout(2500)
    close_modal(page)
    if page.locator("input[name='title[en_US]']").count() == 0:
        page.locator("button[name=submitFormButton]").first.click()
        page.wait_for_timeout(4000)
    page.wait_for_selector("input[name='title[en_US]']")

def fill_core(page):
    page.fill("input[name='title[en_US]']", TITLE)
    page.evaluate(
        """(html) => {
            const ta = document.querySelector('textarea[name="abstract[en_US]"]');
            if (ta) ta.value = html;
            if (window.tinymce) {
                for (const ed of tinymce.editors) ed.setContent(html);
            }
        }""",
        f"<p>{ABSTRACT}</p>",
    )
    def add_tags(label, terms):
        box = page.locator("span.label", has_text=label).locator(
            "xpath=ancestor::div[contains(@class,'section')][1]"
        )
        inp = box.locator("input.ui-autocomplete-input").first
        existing = box.inner_text()
        for t in terms:
            if t in existing:
                continue
            inp.click()
            inp.fill(t)
            inp.press("Enter")
            page.wait_for_timeout(300)
    add_tags("Disciplines", DISCIPLINES)
    add_tags("Keywords", KEYWORDS)

def add_author(page, a):
    page.locator("a.pkp_linkaction_addAuthor").first.click()
    page.wait_for_selector("input[name='givenName[en_US]']")
    page.fill("input[name='givenName[en_US]']", a["given"])
    page.fill("input[name='familyName[en_US]']", a["family"])
    page.fill("input[name=email]", a["email"])
    page.select_option("#country", a["country"])
    page.fill("input[name='affiliation[en_US]']", a["affiliation"])
    if page.locator("#userGroup4").count() and not page.locator("#userGroup4").is_checked():
        page.locator("#userGroup4").check()
    if page.locator("#includeInBrowse").count() and not page.locator("#includeInBrowse").is_checked():
        page.locator("#includeInBrowse").check()
    page.locator(".pkp_modal button[name=submitFormButton], .pkpModalWrapper button[name=submitFormButton]").first.click()
    page.wait_for_timeout(2500)
    # if still open, click Save exact
    if page.locator("input[name='givenName[en_US]']").count():
        page.get_by_role("button", name="Save", exact=True).click()
        page.wait_for_timeout(2500)
    print("added", a["given"], a["family"])

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1400, "height": 1400})
    page = context.new_page()
    page.set_default_timeout(60000)
    page.goto("https://engrxiv.org/index.php/engrxiv/login", wait_until="domcontentloaded")
    page.fill("#username", "andrewsmallbone")
    page.fill("#password", password)
    page.locator("button[type=submit], input[type=submit]").first.click()
    page.wait_for_timeout(2500)
    goto_metadata(page)
    close_modal(page)
    body = page.inner_text("body")
    for a in AUTHORS:
        if a["family"] in body and a["given"] in body:
            print("already present", a["given"])
            continue
        add_author(page, a)
        body = page.inner_text("body")
    dump(page, "authors_added")

    # edit Andrew ORCID
    close_modal(page)
    page.locator("a.show_extras").last.click(force=True)
    page.wait_for_timeout(400)
    if page.locator("a.pkp_linkaction_editAuthor, a[class*=editAuthor]").count():
        page.locator("a.pkp_linkaction_editAuthor, a[class*=editAuthor]").last.click(force=True)
        page.wait_for_timeout(2500)
        dump(page, "edit_andrew")
        if page.locator("input[name=orcid]").count():
            page.evaluate(
                """() => {
                    const el = document.querySelector('input[name=orcid]');
                    if (el) el.value = 'https://orcid.org/0000-0001-7843-8967';
                }"""
            )
            page.get_by_role("button", name="Save", exact=True).click()
            page.wait_for_timeout(2000)

    fill_core(page)
    dump(page, "meta_ready")
    # Save and continue on the metadata form (last submitFormButton that says Save and continue)
    page.locator("button[name=submitFormButton]").filter(has_text="Save and continue").last.click()
    page.wait_for_timeout(5000)
    dump(page, "confirm0")
    browser.close()
