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
        assert page.locator("#brief-preview button").is_disabled()
        assert page.locator("#brief-preview input:not([disabled]), #brief-preview select:not([disabled]), #brief-preview textarea:not([disabled])").count() == 0
        assert page.locator('#brief-status').inner_text().startswith("This is a preview")
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        assert not errors, errors
        assert not external, external
        page.close()
    browser.close()
server.shutdown()
print("Agency preview checks passed at four viewport widths.")
