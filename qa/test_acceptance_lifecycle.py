"""Acceptance lifecycle, version history and cross-floor isolation against original demo GIS."""
import copy
import hashlib
import json
from pathlib import Path
from django.test import TestCase, Client, override_settings
from django.core.files.uploadedfile import SimpleUploadedFile
from accounts.models import User
from wayfinding.models import Building, Floor, MapVersion, SourceAsset, AuditLog
from wayfinding.gis import import_floor, build_graph

ROOT = Path(__file__).resolve().parents[1]

@override_settings(PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'])
class AcceptanceLifecycle(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin=User.objects.create_user(username='lifecycle',role='ADMIN')
        cls.mall=Building.objects.create(name='Acceptance source mall')
        cls.mall.admins.add(cls.admin)
        cls.mapping=json.loads((ROOT/'data/demo/connector_mapping.json').read_text(encoding='utf8'))
        for path in (ROOT/'data/demo').glob('floor_map_*.geojson'):
            d=import_floor(path); raw=path.read_bytes()
            f=Floor.objects.create(building=cls.mall,code=path.stem.removeprefix('floor_map_'))
            s=SourceAsset.objects.create(filename=path.name,sha256=hashlib.sha256(raw).hexdigest(),content=raw)
            v=MapVersion.objects.create(floor=f,source=s,features=d['features'],validation=d['validation'],bounds=d['bounds'],graph=build_graph(d['features']))
            f.published=v;f.save()
        cls.mall.connector_mapping=cls.mapping;cls.mall.save()

    def setUp(self):
        self.client.force_login(self.admin)
        self.guest=Client()

    def send(self,method,path,data,client=None):
        return getattr(client or self.client,method)(path,json.dumps(data),content_type='application/json')

    def cp(self,code):
        point=next(e['point'] for l in self.mapping for e in (l['from'],l['to']) if e['floor']==code)
        r=self.send('post',f'/api/admin/buildings/{self.mall.id}/checkpoints',{'floor':code,'name':'QA '+code,'x':point[0],'y':point[1],'active':True,'feature_id':'LIFT_A'})
        self.assertEqual(r.status_code,201,r.content)
        return r.json()

    def route(self,cp,target):
        r=self.send('post','/api/public/routes',{'building_id':self.mall.id,'checkpoint_id':cp['id'],'target_floor':target,'target_feature_id':'LIFT_A','cart':True},self.guest)
        self.assertEqual(r.status_code,201,r.content)
        return r.json()

    def test_TST05_TST17_all_eight_public_routes_and_QR(self):
        codes=['FB','F1','F2','F3','F4','F5','F6','F7']
        for index,code in enumerate(codes):
            cp=self.cp(code)
            self.assertEqual(self.client.get(f'/api/admin/checkpoints/{cp["id"]}/qr').status_code,200)
            result=self.route(cp,codes[-index-1])
            self.assertTrue(result['steps'])
            self.assertTrue(all(s['connector']['type']=='elevator' for s in result['segments'] if s.get('connector')))
        self.assertEqual(len(self.guest.get(f'/api/public/buildings/{self.mall.id}/checkpoints').json()['checkpoints']),8)

    def test_TST02_TST08_history_and_unaffected_floor_routes(self):
        before={f.code:f.published_id for f in self.mall.floors.all()}
        affected=self.route(self.cp('F3'),'F7')
        unchanged=self.route(self.cp('F1'),'F2')
        raw=json.loads((ROOT/'data/demo/floor_map_F5.geojson').read_text(encoding='utf8'))
        # Change a real source unit's metadata in an isolated draft, retaining every geometry.
        unit=next(x for x in raw['features'] if x['properties'].get('role')=='tenant')
        unit['properties']['name']+=' QA VERSION'
        upload=self.client.post(f'/api/admin/buildings/{self.mall.id}/imports',{'files':SimpleUploadedFile('floor_map_F5.geojson',json.dumps(raw).encode())})
        self.assertEqual(upload.status_code,201,upload.content)
        vid=upload.json()['results'][0]['id']
        self.assertEqual(self.send('post',f'/api/admin/versions/{vid}/publish',{}).status_code,200)
        after={f.code:f.published_id for f in self.mall.floors.all()}
        self.assertEqual({k:v for k,v in before.items() if k!='F5'},{k:v for k,v in after.items() if k!='F5'})
        self.assertTrue(self.guest.get(f'/api/public/routes/{affected["id"]}').json()['stale'])
        self.assertFalse(self.guest.get(f'/api/public/routes/{unchanged["id"]}').json()['stale'])
        old=self.client.get(f'/api/admin/versions/{before["F5"]}').json()
        self.assertEqual(old['status'],'archived','Old published version must remain available for UI rollback')
        self.assertEqual(self.send('post',f'/api/admin/versions/{before["F5"]}/rollback',{}).status_code,200)
        self.assertEqual({f.code:f.published_id for f in self.mall.floors.all()},before)

    def test_TST12_move_disable_delete_preserve_geometry(self):
        cp=self.cp('F1'); old={v.id:v.features for v in MapVersion.objects.all()}
        route=self.route(cp,'F7')
        # Reapproval changes revision and invalidates a running route even at the same point.
        self.assertEqual(self.send('patch',f'/api/admin/checkpoints/{cp["id"]}',{'name':'Reapproved'}).status_code,200)
        self.assertTrue(self.guest.get(f'/api/public/routes/{route["id"]}').json()['stale'])
        self.assertEqual(self.send('patch',f'/api/admin/checkpoints/{cp["id"]}',{'x':-999999,'y':-999999}).status_code,400)
        for method,data in [('patch',{'active':False}),('delete',{})]:
            self.assertEqual(self.send(method,f'/api/admin/checkpoints/{cp["id"]}',data).status_code,200)
            self.assertEqual(self.guest.get(f'/api/public/checkpoints/{cp["id"]}').status_code,404)
            self.assertEqual(self.client.get(f'/api/admin/checkpoints/{cp["id"]}/qr').status_code,404)
        self.assertEqual({v.id:v.features for v in MapVersion.objects.all()},old)

    def test_TST09_route_session_is_private_and_building_scoped(self):
        cp=self.cp('F1'); route=self.route(cp,'F7')
        self.assertEqual(Client().get(f'/api/public/routes/{route["id"]}').status_code,404)
        other=Building.objects.create(name='Other')
        self.assertEqual(self.send('post','/api/public/routes',{'building_id':other.id,'checkpoint_id':cp['id'],'target_floor':'F7','target_feature_id':'LIFT_A'},self.guest).status_code,404)
