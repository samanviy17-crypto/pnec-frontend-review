"""AI reference integration. Local rendered pages and isolated Flask test-client transport only."""
from pathlib import Path
import json,secrets,subprocess as sp,sys,mimetypes
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright,expect
site=Path(sys.argv[1]).resolve()
api=Path(sys.argv[2]).resolve()
host='http://127.0.0.1:4000'
assert (site/'pages/checklist.html').is_file()
def read():
 while True:
  line=proc.stdout.readline()
  if not line:raise RuntimeError('Flask fixture exited')
  if line.startswith('JSON '):return json.loads(line[5:])
def route(r):
 req=r.request;u=urlsplit(req.url)
 if u.hostname!='127.0.0.1':return r.abort()
 if u.path.startswith('/api/'):
  headers={'Access-Control-Allow-Origin':host,'Access-Control-Allow-Credentials':'true','Access-Control-Allow-Headers':'authorization,content-type,x-csrf-token','Access-Control-Allow-Methods':'GET,POST,DELETE,PATCH,OPTIONS'}
  if req.method=='OPTIONS':return r.fulfill(status=204,headers=headers)
  payload=dict(path=u.path+('?'+u.query if u.query else ''),method=req.method,headers={'Origin':host,'Authorization':req.headers.get('authorization','')})
  if req.post_data:payload['json']=req.post_data_json
  proc.stdin.write(json.dumps(payload)+'\n');proc.stdin.flush()
  code,result=read()
  return r.fulfill(status=code,headers=headers,json=result)
 f=(site/u.path.lstrip('/')).resolve()
 if site in f.parents and f.is_file():return r.fulfill(path=f,content_type=mimetypes.guess_type(f)[0] or 'application/octet-stream')
 r.fulfill(status=404)
def visit(path):
 p.goto(host+'/pages/'+path+'.html',wait_until='domcontentloaded')
def languages(selector):
 for lang in ['es','hi','ko','ar','zh','en']:
  p.evaluate('v=>window.PNECLocale.setLanguage(v)',lang)
  assert p.locator('html').get_attribute('dir')==('rtl' if lang=='ar' else 'ltr')
  assert p.locator(selector).is_visible(),selector
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(lang,selector,p.evaluate('document.documentElement.scrollWidth'))
def exercise(width):
 global p
 context=browser.new_context(viewport={'width':width,'height':900},service_workers='block',accept_downloads=True)
 context.add_init_script('localStorage.setItem("pnec_token",'+json.dumps(identity['token'])+');localStorage.setItem("pnec_user",'+json.dumps(json.dumps(identity['user']))+');')
 context.route('**/*',route)
 p=context.new_page()
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_default_timeout(6000)
 visit('checklist')
 panel=p.locator('#household-actions')
 expect(panel).to_be_visible()
 panel.get_by_label('Confirm household').check()
 panel.get_by_label('Stored gallons').fill('8')
 panel.get_by_label('Number of pets').fill('1')
 panel.get_by_label('Earthquake',exact=True).check()
 panel.get_by_role('button',name='Generate plan').click()
 expect(panel).to_contain_text('33%')
 expect(panel).to_contain_text('Shortfall: 4')
 panel.get_by_label('Household contact plan').check()
 expect(panel).to_contain_text('50%')
 p.locator('#cb-batteries').uncheck()
 expect(panel).to_contain_text('33%')
 p.locator('#cb-batteries').check()
 expect(panel).to_contain_text('50%')
 languages('#household-actions')
 print('PASS planner, account sync',width,flush=True)
 filters=p.locator('#hazard-reporting .pnec-ref')
 expect(filters).to_contain_text('Matching reports: 1')
 filters.get_by_label('Report status').select_option('resolved')
 expect(filters).to_contain_text('Matching reports: 0')
 expect(p.locator('#hazard-reporting article:visible')).to_have_count(0)
 filters.get_by_label('Report status').select_option('open')
 expect(p.locator('#hazard-reporting article:visible')).to_have_count(1)
 languages('#hazard-reporting .pnec-ref')
 print('PASS scoped filters',width,flush=True)
 visit('volunteer')
 card=p.locator('.community-tools article').filter(has_text='Example shift')
 expect(card).to_contain_text('Spots remaining: 2')
 card.get_by_text('Claim a slot').click()
 expect(card).to_contain_text('Already signed up')
 p.reload()
 expect(card).to_contain_text('Spots remaining: 1')
 card.get_by_text('Cancel my signup').click()
 expect(card).to_contain_text('Spots remaining: 2')
 languages('.shift-eligibility')
 print('PASS signup, reload, cancellation',width,flush=True)
 visit('community-events-and-activities')
 entry=p.locator('#events-list-container details').filter(has_text='Practice event')
 entry.locator('summary').click()
 entry.locator('.ref-pick').click()
 expect(p.locator('#event-picks')).to_contain_text('1 / 20')
 p.locator('#cal-next-btn').click()
 p.reload()
 box=p.locator('#event-picks')
 expect(box).to_contain_text('1 / 20')
 languages('#event-picks')
 box.get_by_text('Preview document and flyer').click()
 expect(box.locator('textarea')).to_have_value(__import__('re').compile('Practice event[\\s\\S]*event='))
 with p.expect_download() as dl:box.get_by_text('Download flyer (PNG)').click()
 assert dl.value.path().read_bytes().startswith(b'\x89PNG')
 box.get_by_text('Clear picks').click()
 expect(box.locator('textarea')).to_have_count(0)
 assert not errors,errors
 print('PASS picks, month, reload, document, PNG, clearing, six locales and RTL',width,flush=True)
 context.close()
fixture=Path(__file__).with_name('session.py').read_text()
with sp.Popen(['docker','run','--rm','-i','--pull','never','--network','none','--read-only','--tmpfs','/tmp:rw,mode=1777','-e','CPT_FIXTURE=yes','-e','FLASK_ENV=development','-e','SECRET_KEY='+secrets.token_hex(32),'-e','MAIL_DELIVERY=disabled','-v',str(api)+':/app:ro','--entrypoint','python','pnec-local:launch-arm64','-B','-c',fixture],stdin=sp.PIPE,stdout=sp.PIPE,text=True) as proc:
 identity=read()
 with sync_playwright() as pw:
  browser=pw.chromium.launch(channel='chrome')
  for width in [1440,390]:exercise(width)
  browser.close()
