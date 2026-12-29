from pathlib import Path
import http.server, threading, json, urllib.parse
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/"docs"
class Handler(http.server.SimpleHTTPRequestHandler):
 def __init__(self,*args,**kwargs):
  super().__init__(*args,directory=str(root),**kwargs)
 def log_message(self,*args): pass
server=http.server.ThreadingHTTPServer(("127.0.0.1",0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}/"
pages=["index.html","services.html","web-design.html","ecommerce.html","paid-media.html","programmatic.html","calculator.html","mockup.html","work.html","process.html","pricing.html","about.html","contact.html","privacy.html","journal.html","journal-website-brief.html","journal-cpm-planning.html","journal-chatgpt-ads-india.html"]
try:
 with sync_playwright() as p:
  browser=p.chromium.launch()
  for width in (320,390,768,1440):
   page=browser.new_page(viewport={"width":width,"height":900},reduced_motion="reduce")
   errors, external, writes=[],[],[]
   page.on("pageerror",lambda e:errors.append(str(e)))
   page.on("request",lambda r:external.append(r.url) if not r.url.startswith(base) else None)
   page.on("request",lambda r:writes.append(r.method) if r.method not in ("GET","HEAD") else None)
   for file in pages:
    response=page.goto(base+file)
    assert response.status==200,(file,response.status)
    assert page.locator("h1").count()==1,file
    canonical=page.locator('link[rel=canonical]').get_attribute('href')
    expected='https://goodbyte-studio.github.io/adtivio-site/'+('' if file=='index.html' else file)
    assert canonical==expected,(file,canonical)
    assert json.loads(page.locator('script[type="application/ld+json"]').inner_text())['url']==expected
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"),(file,width,page.evaluate("[...document.querySelectorAll(\'body *\')].filter(e=>e.getBoundingClientRect().right>innerWidth+.5).slice(0,10).map(e=>[e.tagName,e.className,e.getBoundingClientRect().right])"))
    for href in page.locator("a[href]").evaluate_all("xs=>xs.map(x=>x.getAttribute('href'))"):
     if href.startswith(('https://','http://')): continue
     path=urllib.parse.urlsplit(urllib.parse.urljoin(base+file,href)).path.lstrip('/')
     assert not path or (root/path).is_file(),(file,href,path)
   page.goto(base)
   if width <= 550:
    assert page.locator('nav[aria-label="Main navigation"] a').evaluate_all('xs=>xs.every(x=>x.getBoundingClientRect().height>=44)')
   assert page.locator('.concept-site svg').count()>=3
   page.locator('nav[aria-label="Main navigation"] a[href="services.html"]').focus()
   assert page.locator('nav[aria-label="Main navigation"] a[href="services.html"]').evaluate('el=>el===document.activeElement')
   page.keyboard.press('Enter')
   page.wait_for_url('**/services.html')
   assert page.url.endswith('services.html')
   page.locator('#services a[href="ecommerce.html"]').click()
   assert page.url.endswith('ecommerce.html')
   page.locator('nav[aria-label="Main navigation"] a[href="pricing.html"]').click()
   assert page.url.endswith('pricing.html')
   assert page.locator('.planning-grid[data-market=INR]').is_visible()
   assert page.locator('.planning-grid[data-market=USD]').is_hidden()
   assert '₹10–15k' in page.locator('.planning-grid[data-market=INR]').inner_text()
   page.locator('#market-currency').select_option('USD')
   assert page.locator('.planning-grid[data-market=USD]').is_visible()
   assert page.locator('.planning-grid[data-market=INR]').is_hidden()
   assert '$600–1,000' in page.locator('.planning-grid[data-market=USD]').inner_text()
   page.locator('nav[aria-label="Main navigation"] a[href="journal.html"]').click()
   page.locator('#articles a[href="journal-website-brief.html"]').click()
   assert page.url.endswith('journal-website-brief.html')
   page.goto(base+'paid-media.html')
   assert 'Estimate impressions' in page.locator('a[href="calculator.html"]').first.inner_text()
   page.locator('a[href="journal-chatgpt-ads-india.html"]').click()
   assert page.url.endswith('journal-chatgpt-ads-india.html')
   assert '40,000 estimated impressions' in page.locator('#article').inner_text()
   assert 'hypothetical input' in page.locator('#article').inner_text()
   assert page.locator('#article a[href^="https://help.openai.com/"]').count()==4
   assert 'No campaign was run' in page.locator('#article').inner_text()
   page.locator('nav[aria-label="Main navigation"] a[href="journal.html"]').click()
   assert page.locator('#articles a[href="journal-chatgpt-ads-india.html"]').count()==1
   page.locator('nav[aria-label="Main navigation"] a[href="mockup.html"]').click()
   assert page.locator('#brief-status').inner_text().startswith('Preview only')
   page.locator('#brief-next').click()
   assert 'Step 1' in page.locator('#step-label').inner_text()
   page.locator('[name=business]').fill('Fictional studio')
   page.locator('[name=type]').select_option('Business website')
   page.locator('[name=goals]').fill('Synthetic website')
   page.locator('#brief-next').click()
   page.locator('[name=pages]').fill('Home and contact')
   page.locator('#brief-back').click()
   assert page.locator('[name=business]').input_value()=='Fictional studio'
   page.locator('#brief-next').click()
   page.locator('#brief-next').click()
   page.locator('[name=contact]').fill('Fictional person')
   page.locator('[name=email]').fill('test@example.invalid')
   page.locator('#brief-submit').click()
   assert 'Preview only' in page.locator('#brief-status').inner_text()
   page.locator('[name=consent]').check()
   page.locator('#brief-submit').click()
   assert 'Nothing was saved or sent' in page.locator('#brief-status').inner_text()
   page.locator('footer a[href="calculator.html"]').click()
   assert page.locator('#estimate-result').inner_text()==''
   page.locator('#estimate-form button').click()
   assert 'positive budget' in page.locator('#estimate-result').inner_text()
   page.locator('#estimate-value').fill('100')
   page.locator('#estimate-cpm').fill('0')
   page.locator('#estimate-form button').click()
   assert 'positive' in page.locator('#estimate-result').inner_text()
   page.locator('#estimate-cpm').fill('10')
   page.locator('#estimate-currency').select_option('USD')
   page.locator('#estimate-form button').click()
   assert '10,000' in page.locator('#estimate-result').inner_text()
   page.locator('#estimate-mode').select_option('budget')
   page.locator('#estimate-value').fill('10000.5')
   page.locator('#estimate-form button').click()
   assert 'whole number' in page.locator('#estimate-result').inner_text()
   page.locator('#estimate-value').fill('10000')
   page.locator('#estimate-form button').click()
   assert 'USD' in page.locator('#estimate-result').inner_text() and '100.00' in page.locator('#estimate-result').inner_text()
   page.locator('#estimate-currency').select_option('INR')
   page.locator('#estimate-form button').click()
   assert 'INR' in page.locator('#estimate-result').inner_text()
   page.locator('#estimate-value').fill('-1')
   page.locator('#estimate-form button').click()
   assert 'positive' in page.locator('#estimate-result').inner_text()
   page.locator('#estimate-value').fill('10000')
   page.locator('#estimate-cpm').fill('1e308')
   page.locator('#estimate-form button').click()
   assert 'outside the supported range' in page.locator('#estimate-result').inner_text()
   page.locator('footer a[href="programmatic.html"]').click()
   assert page.locator('#ecosystem .card').count()==3
   assert 'agreed in writing' in page.locator('.partnership-terms').inner_text()
   page.goto(base+'#brief')
   assert page.locator('#brief a[href="mockup.html"]').is_visible()
   assert page.evaluate('localStorage.length === 0 && sessionStorage.length === 0')
   assert not errors and not external and not writes,(errors,external,writes)
   print('PASS all 18 pages, links and controls',width)
   page.close()
  browser.close()
finally: server.shutdown()
