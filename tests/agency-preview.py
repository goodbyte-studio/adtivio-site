from pathlib import Path
import http.server
import threading
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1] / "docs"
class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(root), **kwargs)
server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}/"
with sync_playwright() as p:
    browser = p.chromium.launch()
    for width in (320,390,768,1440):
        page = browser.new_page(viewport={"width":width,"height":900})
        errors, external, writes = [], [], []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("request", lambda r: external.append(r.url) if not r.url.startswith(base) else None)
        page.on("request", lambda r: writes.append(r.method) if r.method not in ("GET", "HEAD") else None)
        page.goto(base)
        assert "See your website before you buy it" in page.locator("h1").inner_text()
        assert page.locator("h1").count() == 1
        page.locator("nav a[href='#brief']").click()
        assert page.locator('#brief-status').inner_text().startswith("Preview only")
        page.locator('#brief-next').click()
        assert "Step 1" in page.locator('#step-label').inner_text()
        page.locator('[name=business]').fill("Fictional Example")
        page.locator('[name=type]').select_option("Business website")
        page.locator('[name=goals]').fill("A synthetic site.")
        page.locator('#brief-next').click()
        assert "Step 2" in page.locator('#step-label').inner_text()
        page.locator('[name=pages]').fill("Home and pricing")
        page.locator('#brief-back').click()
        assert page.locator('[name=business]').input_value() == "Fictional Example"
        page.locator('#brief-next').click()
        page.locator('#brief-next').click()
        page.locator('[name=contact]').fill("Example Person")
        page.locator('[name=email]').fill("test@example.invalid")
        page.locator('#brief-submit').click()
        assert "Preview only" in page.locator('#brief-status').inner_text()
        page.locator('[name=consent]').check()
        page.locator('#brief-submit').click()
        assert "Nothing was saved or sent" in page.locator('#brief-status').inner_text()
        # Two-way local estimate; no hard-coded CPM or FX conversion.
        page.locator('#estimate-form button').click()
        assert 'positive budget' in page.locator('#estimate-result').inner_text()
        assert page.locator('#estimate-value').get_attribute('aria-invalid') == 'true'
        page.locator('#estimate-value').fill("100")
        page.locator('#estimate-cpm').fill("0")
        page.locator('#estimate-form button').click()
        assert 'positive' in page.locator('#estimate-result').inner_text()
        page.locator('#estimate-cpm').fill("10")
        page.locator('#estimate-currency').select_option("USD")
        page.locator('#estimate-form button').click()
        assert '10,000' in page.locator('#estimate-result').inner_text()
        page.locator('#estimate-mode').select_option("budget")
        assert 'Target impressions' in page.locator('#estimate-value-label').inner_text()
        page.locator('#estimate-value').fill("10000.5")
        page.locator('#estimate-form button').click()
        assert 'whole number' in page.locator('#estimate-result').inner_text()
        page.locator('#estimate-value').fill("10000")
        page.locator('#estimate-form button').click()
        assert 'USD' in page.locator('#estimate-result').inner_text()
        assert '100.00' in page.locator('#estimate-result').inner_text()
        page.locator('#estimate-currency').select_option("INR")
        page.locator('#estimate-form button').click()
        assert 'INR' in page.locator('#estimate-result').inner_text()
        assert '100.00' in page.locator('#estimate-result').inner_text()
        page.locator('#estimate-value').fill("-1")
        page.locator('#estimate-form button').click()
        assert 'positive' in page.locator('#estimate-result').inner_text()
        page.locator('#estimate-value').fill("10000")
        page.locator('#estimate-cpm').fill("1e308")
        page.locator('#estimate-form button').click()
        assert 'outside the supported range' in page.locator('#estimate-result').inner_text()
        assert page.evaluate("localStorage.length === 0 && sessionStorage.length === 0")
        assert page.url == base+'#brief'
        page.locator("#focus a[href='#ecosystem']").click()
        assert page.url == base+'#ecosystem'
        assert page.locator('#ecosystem .card').count()==3
        terms=page.locator('.partnership-terms').inner_text()
        assert 'agreed in writing' in terms and 'No fixed fee or percentage' in terms
        page.locator("#ecosystem a[href='#brief']").click()
        assert page.url == base+'#brief'
        assert 'Nothing was saved or sent' in page.locator('#brief-status').inner_text()
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        assert not errors, errors
        assert not external, external
        assert not writes, writes
        page.close()
    browser.close()
server.shutdown()
print("Agency preview checks passed at four viewport widths.")
