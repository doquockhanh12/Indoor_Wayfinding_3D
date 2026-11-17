"""Exercise live HTTP+browser; screenshots and renderer details are evidence, not field certification."""
from pathlib import Path
import json,time
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'qa/browser'; OUT.mkdir(exist_ok=True)
BASE='http://127.0.0.1:8010'
creds=json.loads((ROOT/'qa/runtime/credentials.json').read_text())
report={'status':'RUNNING','checks':[],'errors':[],'field_camera':'UNVERIFIED','physical_mobile':'UNVERIFIED'}
def record(name,actual):report['checks'].append({'name':name,'actual':actual})
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(headless=True)
  admin=browser.new_context(base_url=BASE)
  token=admin.request.get('/api/auth/session').json()['csrfToken']
  r=admin.request.post('/api/auth/login',data={'username':'qa-admin','password':creds['admin']},headers={'X-CSRFToken':token})
  assert r.ok,r.status
  token=r.json()['csrfToken']
  buildings=admin.request.get('/api/admin/buildings').json()['buildings'];bid=buildings[0]['id']
  # Explicit test-admin approval of one walkable point per floor, no shipped active CP.
  links=json.loads((ROOT/'data/demo/connector_mapping.json').read_text(encoding='utf8'))
  points={e['floor']:e['point'] for l in links for e in [l['from'],l['to']]}
  existing=admin.request.get(f'/api/admin/buildings/{bid}/checkpoints').json()['checkpoints']
  cps={c['floor']:c for c in existing if c['name'].startswith('QA ')}
  for floor,point in points.items():
   if floor not in cps:
    r=admin.request.post(f'/api/admin/buildings/{bid}/checkpoints',data={'floor':floor,'name':'QA '+floor,'x':point[0],'y':point[1],'feature_id':'LIFT_A','active':True,'verified':False},headers={'X-CSRFToken':token})
    assert r.status==201,(floor,r.status,r.text());cps[floor]=r.json()
  record('admin_approved_checkpoint_eight_floors',list(cps))
  guest=browser.new_context(viewport={'width':1366,'height':768},base_url=BASE)
  page=guest.new_page();page.on('pageerror',lambda e:report['errors'].append(str(e)))
  page.goto('/');page.wait_for_function('window.wayfinder?.state?.floor',timeout=60000)
  page.wait_for_timeout(1000)
  record('floor_options',page.locator('#floor option').all_text_contents());assert page.locator('#floor option').count()==8
  record('renderer',page.evaluate('''()=>{const v=window.wayfinder.view;const gl=v.renderer?.getContext();const ext=gl?.getExtension('WEBGL_debug_renderer_info');return {fallback:!!v.failed,webgl:!!gl,gpu:ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):null}}'''))
  for floor in points:
   page.select_option('#floor',floor);page.wait_for_function('(f)=>window.wayfinder.state.floor===f',arg=floor)
   assert page.evaluate('window.wayfinder.view.features.length')>0
  page.select_option('#checkpoint',str(cps['F1']['id']))
  page.wait_for_function('window.wayfinder.state.checkpoint?.floor === "F1"')
  page.fill('#search','dong hai');page.locator('#results button').first.wait_for(timeout=15000)
  record('search_dong_hai',page.locator('#results').inner_text())
  page.locator('#results button').first.click();page.locator('#find-route').click()
  page.wait_for_function('window.wayfinder.state.route?.steps?.length>0',timeout=60000)
  record('route_f1_dong_hai',page.evaluate('({steps:window.wayfinder.state.route.steps,access:window.wayfinder.state.route.destination_access})'))
  page.screenshot(path=str(OUT/'desktop.png'))
  for i in range(60):page.locator('#view-'+('hallway' if i%2 else 'overview')).click()
  assert not report['errors'],report['errors']
  record('sixty_switches',{'count':60,'uncaught_errors':0,'features':page.evaluate('window.wayfinder.view.features.length')})
  steps=page.evaluate('window.wayfinder.state.route.steps.length')
  for _ in range(steps+1):
   if page.locator('#celebration').is_visible():break
   page.locator('#confirm-step').click()
  assert page.locator('#celebration').is_visible()
  page.locator('#new-route').click()
  assert page.evaluate('window.wayfinder.state.route===null')
  record('complete_and_restart',True)
  page.select_option('#checkpoint',str(cps['FB']['id']))
  page.fill('#search','CITYGYM');page.locator('#results button').first.wait_for(timeout=15000)
  page.locator('#results button').first.click();page.check('#cart');page.locator('#find-route').click()
  page.wait_for_function('window.wayfinder.state.route?.target_floor === "F7"',timeout=60000)
  route=page.evaluate('window.wayfinder.state.route')
  assert all(s['connector']['type']=='elevator' for s in route['segments'] if s.get('connector'))
  record('FB_to_F7_cart',{'floors':list(dict.fromkeys(s['floor'] for s in route['segments'])),'steps':len(route['steps'])})
  for _ in range(len(route['steps'])+1):
   if page.locator('#celebration').is_visible():break
   page.locator('#confirm-step').click()
  assert page.locator('#celebration').is_visible()
  assert page.evaluate('window.wayfinder.state.floor')=='F7'
  page.locator('#new-route').click()
  page.locator('#view-overview').click();page.screenshot(path=str(OUT/'desktop_after_switches.png'))
  page.set_viewport_size({'width':375,'height':812});page.screenshot(path=str(OUT/'mobile.png'))
  page.locator('#menu-toggle').click();page.screenshot(path=str(OUT/'mobile_map.png'))
  record('mobile_document_width',page.evaluate('({scroll:document.documentElement.scrollWidth,viewport:innerWidth})'))
  page.close();browser.close()
 report['status']='PARTIAL_EVIDENCE'
except Exception as e:
 report['status']='FAIL';report['failure']=str(e)
 raise
finally:(OUT/'results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
