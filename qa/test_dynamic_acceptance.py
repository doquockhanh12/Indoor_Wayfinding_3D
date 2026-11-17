"""Actual API import/publish/routing lifecycle for explicitly synthetic other buildings."""
import json
from pathlib import Path
from django.test import TestCase, Client, override_settings
from django.core.files.uploadedfile import SimpleUploadedFile
from accounts.models import User
from wayfinding.models import Floor

ROOT=Path(__file__).resolve().parents[1]

@override_settings(PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'])
class DynamicAcceptance(TestCase):
    def setUp(self):
        self.admin=User.objects.create_user(username='dynamic',role='ADMIN')
        self.client.force_login(self.admin)
        self.guest=Client()

    def send(self,method,path,data,client=None):
        return getattr(client or self.client,method)(path,json.dumps(data),content_type='application/json')

    def upload(self,bid,paths):
        return self.client.post(f'/api/admin/buildings/{bid}/imports',{'files':[SimpleUploadedFile(p.name,p.read_bytes()) for p in paths]})

    def test_TST19_sparse_filename_then_fill_gap(self):
        bid=self.send('post','/api/admin/buildings',{'name':'Synthetic sparse'}).json()['id']
        base=ROOT/'data/synthetic/building_5_floors'
        result=self.upload(bid,[base/'floor_map_F1.geojson',base/'floor_map_F3.geojson'])
        self.assertEqual(result.status_code,201,result.content)
        state=self.client.get(f'/api/admin/buildings/{bid}/floors').json()
        self.assertEqual((state['count'],state['highest'],state['missing']),(2,'F3',['F2']))
        self.assertEqual(self.guest.get(f'/api/public/buildings/{bid}/floors').json()['count'],0)
        self.assertEqual(self.upload(bid,[base/'floor_map_F2.geojson']).status_code,201)
        self.assertEqual(self.client.get(f'/api/admin/buildings/{bid}/floors').json()['count'],3)

    def test_TST20_two_five_ten_floor_import_publish_route_isolated(self):
        previous={}
        for count in (2,5,10):
            bid=self.send('post','/api/admin/buildings',{'name':f'Synthetic {count}'}).json()['id']
            base=ROOT/f'data/synthetic/building_{count}_floors'
            result=self.upload(bid,sorted(base.glob('floor_map_*.geojson')))
            self.assertEqual(result.status_code,201,result.content)
            for version in result.json()['results']:
                self.assertEqual(self.send('post',f'/api/admin/versions/{version["id"]}/publish',{}).status_code,200)
            links=json.loads((base/'connector_mapping.json').read_text(encoding='utf8'))
            self.assertEqual(self.send('patch',f'/api/admin/buildings/{bid}/connectors',{'connectors':links}).status_code,200)
            cp=self.send('post',f'/api/admin/buildings/{bid}/checkpoints',{'floor':'F1','name':'Synthetic start','x':2,'y':2,'active':True}).json()
            route=self.send('post','/api/public/routes',{'building_id':bid,'checkpoint_id':cp['id'],'target_floor':f'F{count}','target_feature_id':'shop','cart':True},self.guest)
            self.assertEqual(route.status_code,201,route.content)
            self.assertEqual(len(route.json()['map_versions']),count)
            summary=self.guest.get(f'/api/public/buildings/{bid}/floors').json()
            self.assertEqual((summary['count'],summary['highest']),(count,f'F{count}'))
            for old_id,old_versions in previous.items():
                self.assertEqual(dict(Floor.objects.filter(building_id=old_id).values_list('code','published_id')),old_versions)
                bad=self.send('post','/api/public/routes',{'building_id':old_id,'checkpoint_id':cp['id'],'target_floor':'F1','target_feature_id':'shop'},self.guest)
                self.assertEqual(bad.status_code,404)
            previous[bid]=dict(Floor.objects.filter(building_id=bid).values_list('code','published_id'))

    def test_TST03_invalid_draft_cannot_publish_or_affect_active(self):
        bid=self.send('post','/api/admin/buildings',{'name':'Invalid test'}).json()['id']
        base=ROOT/'data/synthetic'
        vid=self.upload(bid,[base/'building_2_floors/floor_map_F1.geojson']).json()['results'][0]['id']
        self.assertEqual(self.send('post',f'/api/admin/versions/{vid}/publish',{}).status_code,200)
        for kind in ('missing_corridor','overlap','disconnected'):
            r=self.upload(bid,[base/f'invalid/{kind}/floor_map_F1.geojson'])
            self.assertEqual(r.status_code,201,r.content)
            draft=r.json()['results'][0]
            self.assertTrue(draft['validation']['errors'],kind)
            self.assertEqual(self.send('post',f'/api/admin/versions/{draft["id"]}/publish',{}).status_code,400)
            self.assertEqual(self.guest.get(f'/api/public/buildings/{bid}/floors/F1').json()['version'],vid)
