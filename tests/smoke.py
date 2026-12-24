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
   page.get_by_role('link',name='Explore the concept').click()
   assert page.url.endswith('#focus')
   page.get_by_role('link',name='Status',exact=True).click()
   assert page.url.endswith('#status')
   assert not errors and not external,(errors,external)
   ctx.close();print('PASS responsive viewport',width)
  browser.close()
finally:server.shutdown()
