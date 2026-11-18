import json
import secrets
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from shapely.geometry import Polygon, mapping
from accounts.models import User
from wayfinding.models import Building, Floor, MapVersion, Checkpoint
from wayfinding.gis.routing import route_floor, route_building


def _poly(fid, role, coords, floor='F1', **extra):
    return {
        'type': 'Feature',
        'id': fid,
        'properties': {'id': fid, 'role': role, 'name': fid, 'floor': floor, **extra},
        'geometry': mapping(Polygon(coords)),
    }


def _floor_geojson(floor='F1'):
    return {
        'type': 'FeatureCollection',
        'features': [
            # Corridor [0..20, 0..20] with asymmetric hole [9..13, 8..12]; connectors & units sit outside and share boundary
            {
                'type': 'Feature',
                'id': f'hall_{floor}',
                'properties': {'id': f'hall_{floor}', 'role': 'corridor', 'name': f'Hall {floor}', 'floorId': floor},
                'geometry': mapping(Polygon(
                    [(0, 0), (20, 0), (20, 20), (0, 20)],
                    holes=[[(9, 8), (13, 8), (13, 12), (9, 12)]],
                )),
            },
            _poly(f'obs_{floor}', 'obstacle', [(9, 8), (13, 8), (13, 12), (9, 12)], floor),
            _poly('esc', 'escalator', [(2, 20), (4, 20), (4, 22), (2, 22)], floor, core_id='ESC_1'),
            _poly('lift', 'elevator', [(18, 20), (20, 20), (20, 22), (18, 22)], floor, core_id='LIFT_1'),
            _poly(f'shop_{floor}', 'unit', [(20, 2), (22, 2), (22, 4), (20, 4)], floor),
        ],
    }


@override_settings(
    PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'],
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
)
class NewFeaturesQATests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username='superadmin', role='SUPERADMIN', password=secrets.token_urlsafe(16))
        self.admin1 = User.objects.create_user(username='admin1', email='admin1@example.test', role='ADMIN', password='StrongPass123!')
        self.admin2 = User.objects.create_user(username='admin2', email='admin2@example.test', role='ADMIN', password='StrongPass123!')

    def _upload(self, bid, floor_code):
        payload = _floor_geojson(floor_code)
        f = SimpleUploadedFile(f'floor_map_{floor_code}.geojson', json.dumps(payload).encode(), content_type='application/geo+json')
        return self.client.post(f'/api/admin/buildings/{bid}/imports', {'files[]': f})

    def test_theta_star_chooses_geometrically_shorter_branch(self):
        # Asymmetric obstacle centered around x=11: start (14,2) -> end (14,18) is shorter via right side (x=14)
        feats = _floor_geojson('F1')['features']
        pts = route_floor(feats, [14, 2], [14, 18])
        dist = sum(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5 for a, b in zip(pts, pts[1:]))
        self.assertLess(dist, 16.5)
        self.assertTrue(all(p[0] >= 13.0 for p in pts))

    def test_draft_delete_and_batch_publish_and_connector_catalog(self):
        self.client.force_login(self.admin1)
        b_res = self.client.post('/api/admin/buildings', json.dumps({'name': 'QA Mall'}), content_type='application/json')
        self.assertEqual(b_res.status_code, 201)
        bid = b_res.json()['id']

        v1 = self._upload(bid, 'F1').json()['results'][0]['id']
        v2 = self._upload(bid, 'F2').json()['results'][0]['id']
        v3 = self._upload(bid, 'F3').json()['results'][0]['id']

        # Delete draft v3 then re-upload
        self.assertEqual(self.client.delete(f'/api/admin/versions/{v3}').status_code, 200)
        self.assertFalse(MapVersion.objects.filter(pk=v3).exists())
        v3 = self._upload(bid, 'F3').json()['results'][0]['id']

        # Batch publish all 3 floors
        pub = self.client.post(
            f'/api/admin/buildings/{bid}/publish-batch',
            json.dumps({'version_ids': [v1, v2, v3]}),
            content_type='application/json',
        )
        self.assertEqual(pub.status_code, 200, pub.content)
        self.assertEqual(pub.json()['published'], ['F1', 'F2', 'F3'])

        # Cannot delete published version
        self.assertEqual(self.client.delete(f'/api/admin/versions/{v1}').status_code, 400)

        # Catalog returns adjacent escalator pairs and elevator stops
        cat = self.client.get(f'/api/admin/buildings/{bid}/connectors/catalog').json()
        self.assertEqual(cat['floors'], ['F1', 'F2', 'F3'])
        self.assertEqual(len(cat['pairs']), 2)
        self.assertEqual(cat['elevators'][0]['connector_id'], 'LIFT_1')

        # Direct elevator F1->F3 (cost 3) beats 2x escalator F1->F2->F3 (2+2=4)
        floors_data = {f.code: f.published.features for f in Floor.objects.filter(building_id=bid)}
        links = [
            {'connector_id': 'ESC_1', 'type': 'escalator', 'direction': 'both', 'cost': 2, 'evidence': 'F1/F2', 'from': {'floor': 'F1', 'feature_id': 'esc', 'point': [3, 20]}, 'to': {'floor': 'F2', 'feature_id': 'esc', 'point': [3, 20]}},
            {'connector_id': 'ESC_1', 'type': 'escalator', 'direction': 'both', 'cost': 2, 'evidence': 'F2/F3', 'from': {'floor': 'F2', 'feature_id': 'esc', 'point': [3, 20]}, 'to': {'floor': 'F3', 'feature_id': 'esc', 'point': [3, 20]}},
            {'connector_id': 'LIFT_1', 'type': 'elevator', 'direction': 'both', 'cost': 3, 'evidence': 'F1/F3', 'from': {'floor': 'F1', 'feature_id': 'lift', 'point': [19, 20]}, 'to': {'floor': 'F3', 'feature_id': 'lift', 'point': [19, 20]}},
        ]
        res = route_building(floors_data, 'F1', [11, 18], 'F3', [11, 18], links)
        used = [s['connector']['connector_id'] for s in res['segments'] if s.get('connector')]
        self.assertEqual(used, ['LIFT_1'])

    def test_checkpoint_batch_import_and_building_owner_permissions(self):
        self.client.force_login(self.admin1)
        bid = self.client.post('/api/admin/buildings', json.dumps({'name': 'Owner Mall'}), content_type='application/json').json()['id']
        v1 = self._upload(bid, 'F1').json()['results'][0]['id']
        self.client.post(f'/api/admin/versions/{v1}/publish', json.dumps({}), content_type='application/json')

        # Import valid + invalid checkpoints
        imp = self.client.post(
            f'/api/admin/buildings/{bid}/checkpoints/import',
            json.dumps({
                'activate_all': True,
                'data': {
                    'F1': [
                        {'name': 'Gate East', 'point': [2, 2], 'feature_id': 'shop_F1'},
                        {'name': 'Inside Obstacle', 'point': [11, 10]},
                    ],
                    'F9': [{'name': 'Missing Floor', 'point': [1, 1]}],
                },
            }),
            content_type='application/json',
        )
        self.assertEqual(imp.status_code, 201, imp.content)
        self.assertEqual(imp.json()['total_created'], 1)
        self.assertEqual(imp.json()['total_skipped'], 2)
        self.assertTrue(Checkpoint.objects.get(floor__building_id=bid, name='Gate East').active)

        # Owner adds admin2 by email
        add_res = self.client.post(f'/api/admin/buildings/{bid}/admins', json.dumps({'identifier': 'admin2@example.test'}), content_type='application/json')
        self.assertEqual(add_res.status_code, 201)

        # admin2 can view building, cannot manage building admins (403)
        self.client.force_login(self.admin2)
        b_list = self.client.get('/api/admin/buildings').json()['buildings']
        self.assertEqual(len(b_list), 1)
        self.assertFalse(b_list[0]['is_owner'])
        self.assertEqual(self.client.get(f'/api/admin/buildings/{bid}/admins').status_code, 403)

        # Owner removes admin2
        self.client.force_login(self.admin1)
        self.assertEqual(self.client.delete(f'/api/admin/buildings/{bid}/admins/{self.admin2.id}').status_code, 200)
        self.assertEqual(self.client.delete(f'/api/admin/buildings/{bid}/admins/{self.admin1.id}').status_code, 400)

    def test_admin_email_login_emails_and_permanent_delete(self):
        # Admin can log in using email
        login_res = self.client.post('/api/auth/login', json.dumps({'username': 'ADMIN1@example.test', 'password': 'StrongPass123!'}), content_type='application/json')
        self.assertEqual(login_res.status_code, 200)
        self.client.logout()

        # Invite email vs Forgot password email content
        self.client.force_login(self.owner)
        mail.outbox.clear()
        inv = self.client.post('/api/owner/admins', json.dumps({'username': 'newadmin', 'email': 'newadmin@example.test'}), content_type='application/json')
        self.assertEqual(inv.status_code, 201)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('Indoor Wayfinding 3D', mail.outbox[0].subject)
        self.assertIn('Thư mời', mail.outbox[0].subject)
        self.assertIn('Đỗ Quốc Khánh', mail.outbox[0].body)
        self.assertNotIn('superadmin', mail.outbox[0].body.lower())

        # Permanent delete removes user
        new_id = inv.json()['id']
        del_res = self.client.delete(
            f'/api/owner/admins/{new_id}',
            json.dumps({'permanent': True, 'confirm_last_admin': True}),
            content_type='application/json',
        )
        self.assertEqual(del_res.status_code, 200)
        self.assertFalse(User.objects.filter(pk=new_id).exists())

    def test_custom_error_pages_and_api_json_errors(self):
        from django.test import RequestFactory
        from config.urls import error_400, error_403, error_404, error_500
        # 403 HTML page for restricted console when anonymous
        r403 = self.client.get('/admin-console/')
        self.assertEqual(r403.status_code, 403)
        self.assertIn('403', r403.content.decode('utf-8'))
        # 404 HTML page for unknown web route
        r404 = self.client.get('/duong-dan-khong-ton-tai/')
        self.assertEqual(r404.status_code, 404)
        self.assertIn('404', r404.content.decode('utf-8'))
        # 404 JSON for unknown /api/ route
        r_api = self.client.get('/api/khong-ton-tai')
        self.assertEqual(r_api.status_code, 404)
        self.assertEqual(r_api.json()['error'], 'Not Found')
        # Direct handlers for 400 and 500 render clean HTML
        rf = RequestFactory()
        self.assertEqual(error_400(rf.get('/bad')).status_code, 400)
        self.assertEqual(error_403(rf.get('/forbidden')).status_code, 403)
        self.assertEqual(error_404(rf.get('/missing')).status_code, 404)
        self.assertEqual(error_500(rf.get('/boom')).status_code, 500)

