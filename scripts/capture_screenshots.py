"""Capture every dashboard page at the requested sizes; always stop our server."""
from pathlib import Path
import json
import socket
import subprocess
import sys
import tempfile
import time
from urllib.request import urlopen

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "reports" / "screenshots"
NAMES = ["executive-summary", "engagement-health", "burnout-risk", "role-career-stage", "manager-action-panel", "engagement-attrition", "methodology", "deep-dive"]
PATHS = ["overview","engagement","burnout","roles","deep-dive","manager-actions","attrition","methodology"]
HEADINGS = ["Executive Summary","Engagement Health","Burnout Risk","Role & Career Stage","Deep Dive","Manager Action Panel","Engagement vs Attrition","Methodology"]


def check_page(page, base, index):
    page.wait_for_url(base + '/' + PATHS[index])
    page.get_by_role('heading', name=HEADINGS[index], exact=True).wait_for()
    page.locator('[data-testid="stStatusWidget"]').wait_for(state='hidden')
    assert page.url == base + '/' + PATHS[index]
    assert not page.locator('[data-testid="stException"]').count()


def navigate(page, base, index):
    page.locator(f'a[href$="{PATHS[index]}"]').click(timeout=6000)
    check_page(page, base, index)


def history(page, base):
    page.goto(base + '/overview')
    check_page(page, base, 0)
    page.locator('[data-testid="stSidebar"]').get_by_text('Yes', exact=True).click()
    page.locator('.view-pill strong').get_by_text('416', exact=True).wait_for()
    # Check each browser history entry against both its URL and visible heading.
    for index in range(1, 5):
        navigate(page, base, index)
    for step, sequence in [(page.go_back, range(3, -1, -1)), (page.go_forward, range(1, 5))]:
        for index in sequence:
            step()
            check_page(page, base, index)
            assert page.locator('.view-pill strong').inner_text() == '416'
            print(step.__name__, page.url, flush=True)
    page.goto(base + '/burnout')
    check_page(page, base, 2)
    print('Direct Burnout passed', flush=True)


# Focus on authored text. Streamlit table canvases deliberately scroll horizontally.
CHECK_TEXT = r"""() => {
 const selector='.hero h1,.hero p,.hero-badges span,.kpi-label,.kpi-value,.kpi-status,.chart-heading h3,.chart-heading p,.insight,.method-card h3,.method-card p,.method-card code,[data-tag] span,[role="tab"]';
 const items=[...document.querySelectorAll(selector)].filter(el=>el.getBoundingClientRect().width && el.getBoundingClientRect().height);
 return items.filter(el=>el.clientWidth && (el.scrollWidth>el.clientWidth+3 || el.scrollHeight>el.clientHeight+3)).map(el=>({text:el.textContent,client:[el.clientWidth,el.clientHeight],scroll:[el.scrollWidth,el.scrollHeight]}));
}"""


def capture():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    report = []
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8") as log:
        server = subprocess.Popen([sys.executable, "-m", "streamlit", "run", str(ROOT / "app.py"), "--server.headless=true", f"--server.port={port}", "--server.address=127.0.0.1", "--browser.gatherUsageStats=false"], cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
        try:
            for _ in range(120):
                if server.poll() is not None:
                    log.seek(0)
                    raise RuntimeError(log.read())
                try:
                    with urlopen(base + "/_stcore/health", timeout=1) as response:
                        if response.status == 200:
                            break
                except OSError:
                    time.sleep(.25)
            else:
                raise RuntimeError("Headless server did not become healthy")
            with sync_playwright() as pw:
                browser = pw.chromium.launch(headless=True)
                try:
                    for width, height in [(1366, 768), (1920, 1080)]:
                        context = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=1)
                        page = context.new_page()
                        errors = []
                        page.on("pageerror", lambda error: errors.append(str(error)))
                        if width == 1366:
                            history(page, base)
                        page.goto(base + '/overview', wait_until="domcontentloaded")
                        page.locator('.st-key-page-nav').wait_for(timeout=90000)
                        page.locator('[data-testid="stStatusWidget"]').wait_for(state="hidden", timeout=90000)
                        page.evaluate("document.fonts.ready")
                        check_page(page, base, 0)
                        links = page.locator('.st-key-page-nav a:visible')
                        for action in ('Collapse sidebar', 'Expand sidebar'):
                            page.get_by_role('button', name=action).click()
                            page.wait_for_timeout(500)
                            assert links.count() == 8
                            for link in links.all():
                                link.click(trial=True, timeout=3000)
                        assert links.count() == 8, links.all_inner_texts()
                        assert len(set(links.evaluate_all('els=>els.map(e=>Math.round(e.getBoundingClientRect().top))'))) == 1
                        # Streamlit's application scrolls internally. Expand its scroll container
                        # only for the screenshot so full_page includes content below the fold.
                        page.add_style_tag(content='html,body {height:auto !important;overflow:visible !important;} [data-testid="stApp"], [data-testid="stAppViewContainer"] {position:relative !important;height:auto !important;overflow:visible !important;} [data-testid="stMain"] {height:auto !important;max-height:none !important;overflow:visible !important;}')
                        for index, name in enumerate(NAMES):
                            if index:
                                navigate(page, base, [0,1,2,3,5,6,7,4][index])
                            panel = page.locator('[data-testid="stMain"]')
                            page.evaluate("window.dispatchEvent(new Event('resize'))")
                            page.wait_for_timeout(900)
                            page.mouse.move(1, 1)
                            current = links.nth(PATHS.index(page.url.split('/')[-1]))
                            assert current.evaluate("a => getComputedStyle(a).backgroundImage.includes('gradient')"), page.url
                            issues = page.evaluate(CHECK_TEXT)
                            chart_issues = panel.locator('.js-plotly-plot').evaluate_all(r"""plots=>plots.flatMap((plot,index)=>{
                                const b=plot.getBoundingClientRect();
                                return [...plot.querySelectorAll('.xtick text,.ytick text,.gtitle,.legendtext,.g-gtitle,.g-xtitle,.g-ytitle,.angularaxistick text')].filter(t=>{
                                    const r=t.getBoundingClientRect();
                                    return r.width && (r.left<b.left-3 || r.right>b.right+3 || r.top<b.top-3 || r.bottom>b.bottom+3);
                                }).map(t=>({plot:index,text:t.textContent}));
                            })""")
                            assert page.locator('[data-testid="stException"]').count() == 0
                            filename = f"{width}x{height}-{index + 1:02d}-{name}.png"
                            page.screenshot(path=str(OUTPUT / filename), full_page=True, animations="disabled")
                            entry = {"file": filename, "text_overflow": issues, "chart_bounds": chart_issues, "browser_errors": list(errors)}
                            report.append(entry)
                            print(json.dumps(entry, ensure_ascii=True), flush=True)
                        context.close()
                finally:
                    browser.close()
            (OUTPUT / "validation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
            assert not any(r["text_overflow"] or r["chart_bounds"] or r["browser_errors"] for r in report), "Review screenshot validation.json for overflow"
        finally:
            server.terminate()
            try:
                server.wait(timeout=15)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait(timeout=5)
    print("Captured all 16 pages/screensizes; headless server stopped.")


if __name__ == "__main__":
    capture()
