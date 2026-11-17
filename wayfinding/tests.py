import json, secrets
from unittest.mock import patch
from django.test import TestCase, override_settings
from django.core.files.uploadedfile import SimpleUploadedFile
from accounts.models import User
from .models import Building, Floor, MapVersion, SourceAsset, Checkpoint, AuditLog
from .gis import import_floor

def feature(fid, role, coords):
    return {'type':'Feature','id':fid,'properties':{'id':fid,'role':role,'name':fid,'floorId':'F1'},'geometry':{'type':'Polygon','coordinates':[coords]}}
DATA={'type':'FeatureCollection','features':[feature('walk','corridor',[[0,0],[10,0],[10,10],[0,10],[0,0]]),feature('lift','elevator',[[10,0],[11,0],[11,1],[10,1],[10,0]]),feature('shop','unit',[[10,2],[11,2],[11,4],[10,4],[10,2]])]}
@override_settings(PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'])
class BackendTests(TestCase):
    def setUp(self):
        self.admin=User.objects.create_user(username='operator',role='ADMIN',password=secrets.token_urlsafe())
        self.client.force_login(self.admin)
        self.building=Building.objects.create(name='Test'); self.building.admins.add(self.admin)
    def postjson(self,path,data): return self.client.post(path,json.dumps(data),content_type='application/json')
    def upload(self,data=DATA):
        f=SimpleUploadedFile('floor_map_F1.geojson',json.dumps(data).encode(),content_type='application/geo+json')
        return self.client.post(f'/api/admin/buildings/{self.building.id}/imports',{'files[]':f})
    def test_import_deduplicates_and_publish_transaction_rolls_back(self):
        first=self.upload(); self.assertEqual(first.status_code,201,first.content)
        vid=first.json()['results'][0]['id']; self.assertEqual(self.upload().json()['results'][0]['id'],vid)
        self.assertEqual(MapVersion.objects.count(),1)
        with patch('wayfinding.views.AuditLog.objects.create',side_effect=RuntimeError('audit failed')):
            with self.assertRaises(RuntimeError): self.postjson(f'/api/admin/versions/{vid}/publish',{})
        self.assertIsNone(Floor.objects.get(building=self.building,code='F1').published_id)
        self.assertEqual(self.postjson(f'/api/admin/versions/{vid}/publish',{}).status_code,200)
    def test_checkpoint_qr_stays_valid_after_move(self):
        vid=self.upload().json()['results'][0]['id']; self.postjson(f'/api/admin/versions/{vid}/publish',{})
        cp=self.postjson(f'/api/admin/buildings/{self.building.id}/checkpoints',{'floor':'F1','name':'Start','x':1,'y':1,'active':True})
        self.assertEqual(cp.status_code,201,cp.content); cid=cp.json()['id']; rev=cp.json()['revision']
        self.assertEqual(self.client.get(f'/api/public/checkpoints/{cid}?revision={rev}').status_code,200)
        result=self.client.patch(f'/api/admin/checkpoints/{cid}',json.dumps({'x':2}),content_type='application/json'); self.assertEqual(result.status_code,200)
        self.assertEqual(self.client.get(f'/api/public/checkpoints/{cid}?revision={rev}').json()['x'],2)
        bad=self.postjson(f'/api/admin/buildings/{self.building.id}/checkpoints',{'floor':'F1','name':'Bad','x':20,'y':20,'active':True})
        self.assertEqual(bad.status_code,400)
    def test_building_isolation(self):
        b=Building.objects.create(name='Other')
        self.assertNotEqual(self.client.get(f'/api/admin/buildings/{b.id}/floors').status_code,200)

    def test_publish_and_rollback_revalidate_only_changed_floor(self):
        import copy
        vid=self.upload().json()['results'][0]['id']; self.postjson(f'/api/admin/versions/{vid}/publish',{})
        f=Floor.objects.get(building=self.building,code='F1')
        other=Floor.objects.create(building=self.building,code='F2')
        src=SourceAsset.objects.create(sha256='b'*64,filename='floor_map_F2.geojson',content=b'other')
        other_v=MapVersion.objects.create(floor=other,source=src,features=[],validation={})
        other.published=other_v; other.save()
        cp=self.postjson(f'/api/admin/buildings/{self.building.id}/checkpoints',{'floor':'F1','name':'Start','x':1,'y':1,'feature_id':'shop','active':True}).json()
        rename=self.client.patch(f'/api/admin/buildings/{self.building.id}/labels/shop',json.dumps({'floor':'F1','name':'New Shop'}),content_type='application/json')
        self.assertEqual(rename.status_code,200)
        updated=copy.deepcopy(DATA); updated['features'][2]['geometry']['coordinates'][0][2][1]=5
        nextid=self.upload(updated).json()['results'][0]['id']
        preview=self.client.get(f'/api/admin/versions/{nextid}').json()
        self.assertIn('shop',preview['diff']['geometry_changed']); self.assertIn(cp['id'],preview['diff']['checkpoint_conflicts'])
        self.assertEqual(self.postjson(f'/api/admin/versions/{nextid}/publish',{}).status_code,200)
        self.assertFalse(Checkpoint.objects.get(pk=cp['id']).active)
        other.refresh_from_db(); self.assertEqual(other.published_id,other_v.id)
        self.assertEqual(self.postjson(f'/api/admin/versions/{vid}/rollback',{}).status_code,200)
        self.assertEqual(Floor.objects.get(pk=f.id).published_id,vid)
        self.assertEqual(self.client.get(f'/api/public/buildings/{self.building.id}/search?q=new').json()['results'][0]['name'],'New Shop')
        self.assertFalse(Checkpoint.objects.get(pk=cp['id']).active)

    def test_import_failure_and_malformed_filename_do_not_change_published(self):
        vid=self.upload().json()['results'][0]['id']; self.postjson(f'/api/admin/versions/{vid}/publish',{})
        for filename,content in [('floor_map_F2.zip',b'zip'),('floor_map_F2.geojson',b'invalid')]:
            result=self.client.post(f'/api/admin/buildings/{self.building.id}/imports',{'files[]':SimpleUploadedFile(filename,content)})
            self.assertEqual(result.status_code,400)
        self.assertEqual(Floor.objects.get(building=self.building,code='F1').published_id,vid)
        self.assertEqual(Floor.objects.filter(building=self.building).count(),1)
