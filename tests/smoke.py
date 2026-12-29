from pathlib import Path
import http.server, threading, urllib.parse
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parents[1]
class Handler(http.server.SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(base/'docs'),**kw)
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_address[1]}/'
shots=base/'qa-screenshots';shots.mkdir(exist_ok=True)
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(headless=True)
  for width,height in [(1440,900),(390,844),(320,720)]:
   ctx=browser.new_context(viewport={'width':width,'height':height},reduced_motion='reduce');page=ctx.new_page();external=[];errors=[]
   def route(r):
    if urllib.parse.urlsplit(r.request.url).hostname!='127.0.0.1':external.append(r.request.url);r.abort()
    else:r.continue_()
   ctx.route('**/*',route);page.on('pageerror',lambda err:errors.append(str(err)))
   assert page.goto(url,wait_until='networkidle').status==200
   assert page.locator('h1').count()==1
   assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
   page.screenshot(path=str(shots/f'landing-{width}.png'),full_page=True)
   page.locator('.hero a[href="mockup.html"]').click()
   assert page.url.endswith('mockup.html')
   assert 'Preview only' in page.locator('#brief-status').inner_text()
   page.screenshot(path=str(shots/f'mockup-{width}.png'),full_page=True)
   page.locator('nav[aria-label="Main navigation"] a[href="services.html"]').click()
   assert page.url.endswith('services.html')
   page.locator('#services a[href="programmatic.html"]').click()
   assert page.url.endswith('programmatic.html')
   assert 'agreed in writing' in page.locator('.partnership-terms').inner_text()
   page.locator('footer a[href="calculator.html"]').click()
   page.locator('#estimate-value').fill('100');page.locator('#estimate-cpm').fill('10')
   page.locator('#estimate-form button').click()
   assert '10,000' in page.locator('#estimate-result').inner_text()
   assert page.evaluate('localStorage.length === 0 && sessionStorage.length === 0')
   assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
   page.screenshot(path=str(shots/f'calculator-{width}.png'),full_page=True)
   assert not errors and not external,(errors,external)
   ctx.close();print('PASS responsive viewport',width)
  browser.close()
finally:server.shutdown()
