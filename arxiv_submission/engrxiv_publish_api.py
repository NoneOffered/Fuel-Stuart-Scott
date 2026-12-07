"""Inspect Vue config for publish capability; try publish API."""
import os, sys, json, re
from pathlib import Path
from playwright.sync_api import sync_playwright

os.environ["PYTHONUNBUFFERED"] = "1"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent
html = (ROOT / "engrxiv_dbg" / "viewed.html").read_text(encoding="utf-8")
m = re.search(r'pkp\.registry\.init\(''app'', "WorkflowPage", (\{.*\})\);', html)
if not m:
    m = re.search(r'WorkflowPage", (\{.*\})\);', html)
if m:
    data = json.loads(m.group(1))
    def find_keys(obj, path=""):
        if isinstance(obj, dict):
            for k, v in obj.items():
                lk = k.lower()
                if any(x in lk for x in ("publish", "status", "permission", "can", "post", "moderat")):
                    val = v if not isinstance(v, (dict, list)) else (str(v)[:200])
                    print(f"{path}.{k} = {val}")
                find_keys(v, path + "." + k)
        elif isinstance(obj, list) and obj and not isinstance(obj[0], (dict, list)):
            pass
        elif isinstance(obj, list):
            for i, v in enumerate(obj[:30]):
                find_keys(v, path + f"[{i}]")
    find_keys(data)
    print("TOP KEYS", list(data.keys()))
    if "publicationList" in data:
        print("publicationList", json.dumps(data["publicationList"], indent=2)[:2000])
    for k in data:
        if k not in ("components", "menu"):
            print("KEY", k, str(data[k])[:300])
else:
    print("no json")

REPO = ROOT.parent
email, password = (REPO / "pwd-arxiv.txt").read_text(encoding="utf-8").strip().splitlines()[:2]

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1400, "height": 900})
    page = context.new_page()
    page.goto("https://engrxiv.org/index.php/engrxiv/login", wait_until="domcontentloaded")
    page.fill("#username", "andrewsmallbone")
    page.fill("#password", password)
    page.locator("button[type=submit], input[type=submit]").first.click()
    page.wait_for_timeout(2500)
    page.goto("https://engrxiv.org/authorDashboard/submission/8018", wait_until="domcontentloaded")
    page.wait_for_timeout(3000)
    # try publish endpoint
    for method, url in [
        ("POST", "https://engrxiv.org/api/v1/submissions/8018/publications/10320/publish"),
        ("PUT", "https://engrxiv.org/api/v1/submissions/8018/publications/10320/publish"),
    ]:
        res = page.evaluate(
            """async ({method, url}) => {
                const r = await fetch(url, {method, credentials:'same-origin', headers:{'Accept':'application/json', 'X-Csrf-Token': (document.querySelector('meta[name=csrf]')||{}).content || ''}});
                const t = await r.text();
                return {status: r.status, text: t.slice(0,1500)};
            }""",
            {"method": method, "url": url},
        )
        print(method, url, res)
    # csrf from page
    csrf = page.evaluate("""() => {
        const m = document.querySelector('meta[name="csrf-token"]');
        if (m) return m.content;
        const i = document.querySelector('input[name=csrfToken]');
        return i ? i.value : '';
    }""")
    print("CSRF", csrf[:20] if csrf else None)
    res = page.evaluate(
        """async (csrf) => {
            const r = await fetch('https://engrxiv.org/api/v1/submissions/8018/publications/10320/publish', {
                method: 'POST', credentials:'same-origin',
                headers: {'Accept':'application/json', 'X-Csrf-Token': csrf, 'X-Requested-With':'XMLHttpRequest'}
            });
            return {status: r.status, text: (await r.text()).slice(0,2000)};
        }""",
        csrf,
    )
    print("PUBLISH", res)
    browser.close()
