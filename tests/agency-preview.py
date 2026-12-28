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
        errors, external = [], []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("request", lambda r: external.append(r.url) if not r.url.startswith(base) else None)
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
        assert page.evaluate("localStorage.length === 0 && sessionStorage.length === 0")
        assert page.url == base+'#brief'
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        assert not errors, errors
        assert not external, external
        page.close()
    browser.close()
server.shutdown()
print("Agency preview checks passed at four viewport widths.")
