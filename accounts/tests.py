import json, secrets
from unittest.mock import patch
from django.test import TestCase, override_settings
from django.core.cache import cache
from .models import User, AdminAccountAudit
@override_settings(PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'])
class AccountTests(TestCase):
    def setUp(self):
        cache.clear(); self.owner=User.objects.create_user(username='superadmin',role='SUPERADMIN',password=secrets.token_urlsafe())
        self.client.force_login(self.owner)
    def call(self,path,data): return self.client.post(path,json.dumps(data),content_type='application/json')
    def test_invitation_token_single_use_and_owner_boundary(self):
        r=self.call('/api/owner/admins',{'username':'worker','email':'worker@example.test'}); self.assertEqual(r.status_code,201)
        token=r.json()['invite_url'].split('token=')[1]; self.client.logout()
        password=secrets.token_urlsafe(24)
        self.assertEqual(self.call('/api/auth/reset',{'token':token,'password':password}).status_code,200)
        self.assertEqual(self.call('/api/auth/reset',{'token':token,'password':password}).status_code,400)
        self.assertEqual(self.call('/api/auth/login',{'username':'worker','password':password}).status_code,200)
        self.assertEqual(self.client.get('/api/owner/admins').status_code,403)
    def test_account_audit_failure_rolls_back_invite(self):
        with patch('accounts.views.AdminAccountAudit.objects.create',side_effect=RuntimeError('audit failed')):
            with self.assertRaises(RuntimeError): self.call('/api/owner/admins',{'username':'rolledback','email':'rollback@example.test'})
        self.assertFalse(User.objects.filter(username='rolledback').exists())
