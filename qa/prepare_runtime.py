"""Isolated acceptance runtime. Random secrets stay in ignored qa/runtime only."""
import os,sys,json,secrets
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
runtime=ROOT/'qa/runtime';runtime.mkdir(exist_ok=True)
os.environ['DJANGO_SETTINGS_MODULE']='config.settings'
os.environ['WAYFINDING_DB']=str(runtime/'acceptance.sqlite3')
import django
django.setup()
from django.core.management import call_command
from django.test import Client
from django.contrib.auth import get_user_model

call_command('migrate',interactive=False,verbosity=0)
credentials_path=runtime/'credentials.json'
if credentials_path.exists():credentials=json.loads(credentials_path.read_text())
else:
 credentials={'owner':secrets.token_urlsafe(30),'admin':secrets.token_urlsafe(30)}
 credentials_path.write_text(json.dumps(credentials),encoding='utf8')
os.environ['SUPERADMIN_PASSWORD']=credentials['owner']
call_command('bootstrap_superadmin');call_command('bootstrap_superadmin')
owner=Client();assert owner.login(username='superadmin',password=credentials['owner'])
User=get_user_model()
if not User.objects.filter(username='qa-admin').exists():
 response=owner.post('/api/owner/admins',json.dumps({'username':'qa-admin','email':'qa-admin@example.invalid'}),content_type='application/json')
 assert response.status_code==201,response.content
 from urllib.parse import urlparse,parse_qs
 token=parse_qs(urlparse(response.json()['invite_url']).query).get('reset')
 if token is None:token=parse_qs(urlparse(response.json()['invite_url']).query).get('token')
 assert token
 reset=Client().post('/api/auth/reset',json.dumps({'token':token[0],'password':credentials['admin']}),content_type='application/json')
 assert reset.status_code==200,reset.content
call_command('seed_demo',admin='qa-admin')
print('Isolated acceptance database ready; credentials not printed; no checkpoint auto-activated.')
