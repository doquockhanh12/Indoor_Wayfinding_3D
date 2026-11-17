"""Independent negative acceptance checks; no fixture credentials are shipped."""
import json
import secrets
from unittest.mock import patch
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.db import transaction, IntegrityError


class SecurityAcceptance(TestCase):
    def setUp(self):
        cache.clear()
        self.User = get_user_model()
        self.owner = self.User.objects.create_user(username='superadmin', role='SUPERADMIN', password=secrets.token_urlsafe(24))
        self.admin = self.User.objects.create_user(username='acceptance-admin', role='ADMIN', email='acceptance@example.invalid', password=secrets.token_urlsafe(24))
        self.owner_client = Client(); self.owner_client.force_login(self.owner)
        self.admin_client = Client(); self.admin_client.force_login(self.admin)

    def send(self, client, method, path, payload):
        if method == 'get': return client.get(path, payload)
        return getattr(client, method)(path, json.dumps(payload), content_type='application/json')

    def test_TST18_owner_cannot_access_any_GIS_namespace(self):
        for method,path in [('get','/api/admin/buildings'),('post','/api/admin/buildings'),('get','/api/public/buildings'),('get','/api/admin/buildings/1/checkpoints'),('post','/api/admin/versions/1/publish'),('post','/api/admin/versions/1/rollback'),('get','/api/admin/checkpoints/1/qr')]:
            with self.subTest(path=path,method=method):
                self.assertEqual(self.send(self.owner_client,method,path,{}).status_code,403)

    def test_TST09_admin_and_guest_cannot_manage_accounts(self):
        for client in [self.admin_client,Client()]:
            for method,path in [('get','/api/owner/admins'),('post','/api/owner/admins'),('patch',f'/api/owner/admins/{self.admin.pk}'),('delete',f'/api/owner/admins/{self.admin.pk}'),('post',f'/api/owner/admins/{self.admin.pk}/reset')]:
                with self.subTest(method=method,path=path):
                    self.assertIn(self.send(client,method,path,{}).status_code,[401,403])

    def test_TST14_csrf_is_enforced_with_valid_admin_session(self):
        client=Client(enforce_csrf_checks=True);client.force_login(self.admin)
        self.assertEqual(self.send(client,'post','/api/admin/buildings',{'name':'Unwanted'}).status_code,403)

    def test_TST18_lock_unlock_does_not_revive_stolen_session(self):
        path=f'/api/owner/admins/{self.admin.pk}'
        self.assertEqual(self.send(self.owner_client,'patch',path,{'is_active':False,'confirm_last_admin':True}).status_code,200)
        self.assertEqual(self.send(self.owner_client,'patch',path,{'is_active':True}).status_code,200)
        self.assertIn(self.admin_client.get('/api/admin/buildings').status_code,[401,403])

    def test_TST18_invite_audit_failure_rolls_back_account(self):
        with patch('accounts.views.AdminAccountAudit.objects.create',side_effect=RuntimeError('simulated audit failure')):
            try:self.send(self.owner_client,'post','/api/owner/admins',{'username':'must-not-persist','email':'rollback@example.invalid'})
            except RuntimeError:pass
        self.assertFalse(self.User.objects.filter(username='must-not-persist').exists())

    def test_TST18_owner_reserved_identity_and_singleton(self):
        with self.assertRaises((IntegrityError,ValueError)):
            with transaction.atomic():
                self.User.objects.create(username='another-owner',role='SUPERADMIN')
        self.owner.refresh_from_db()
        self.assertFalse(self.owner.is_superuser)
        self.assertFalse(self.owner.is_staff)

    def test_TST14_login_rate_limit(self):
        client=Client()
        statuses=[self.send(client,'post','/api/auth/login',{'username':'missing','password':secrets.token_urlsafe(20)}).status_code for _ in range(15)]
        self.assertIn(429,statuses)

    def test_TST18_duplicate_email_cannot_create_second_admin(self):
        result=self.send(self.owner_client,'post','/api/owner/admins',{'username':'different-name','email':self.admin.email.upper()})
        self.assertIn(result.status_code,[400,409])
        self.assertFalse(self.User.objects.filter(username='different-name').exists())

    def test_TST09_guest_and_owner_denied_all_GIS_mutations(self):
        paths=[('post','/api/admin/buildings'),('post','/api/admin/buildings/1/imports'),('post','/api/admin/versions/1/publish'),('post','/api/admin/versions/1/rollback'),('patch','/api/admin/buildings/1/connectors'),('patch','/api/admin/buildings/1/labels/shop'),('post','/api/admin/buildings/1/checkpoints'),('patch','/api/admin/checkpoints/1'),('delete','/api/admin/checkpoints/1'),('get','/api/admin/checkpoints/1/qr')]
        for client in (Client(),self.owner_client):
            for method,path in paths:
                with self.subTest(role='owner' if client is self.owner_client else 'guest',path=path):
                    self.assertEqual(self.send(client,method,path,{}).status_code,403)

    def test_TST14_expired_reset_and_session_rejected(self):
        from datetime import timedelta
        from django.utils import timezone
        from django.contrib.sessions.models import Session
        from accounts.views import issue
        from accounts.models import ResetGrant
        token=issue(self.admin).split('token=')[1]
        ResetGrant.objects.filter(user=self.admin).update(expires_at=timezone.now()-timedelta(seconds=1))
        self.assertEqual(self.send(Client(),'post','/api/auth/reset',{'token':token,'password':secrets.token_urlsafe(24)}).status_code,400)
        Session.objects.filter(session_key=self.admin_client.session.session_key).update(expire_date=timezone.now()-timedelta(seconds=1))
        self.assertEqual(self.admin_client.get('/api/admin/buildings').status_code,403)

    def test_TST14_change_password_invalidates_other_sessions(self):
        old=secrets.token_urlsafe(24); new=secrets.token_urlsafe(24)
        self.admin.set_password(old);self.admin.save()
        first,second=Client(),Client()
        for client in (first,second):
            self.assertEqual(self.send(client,'post','/api/auth/login',{'username':self.admin.username,'password':old}).status_code,200)
        self.assertEqual(self.send(first,'post','/api/auth/password',{'old_password':old,'new_password':new}).status_code,200)
        self.assertEqual(first.get('/api/admin/buildings').status_code,200)
        self.assertEqual(second.get('/api/admin/buildings').status_code,403)
        self.assertEqual(self.send(Client(),'post','/api/auth/login',{'username':self.admin.username,'password':old}).status_code,403)
        self.assertEqual(self.send(Client(),'post','/api/auth/login',{'username':self.admin.username,'password':new}).status_code,200)

    def test_TST18_django_privilege_bypass_and_public_signup_denied(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.User.objects.filter(pk=self.admin.pk).update(is_superuser=True)
        from django.test import RequestFactory
        from wayfinding.views import buildings
        from accounts.views import admins
        request=RequestFactory().get('/');request.user=self.admin
        request.user.is_superuser=True
        self.assertEqual(buildings(request).status_code,403)
        self.assertEqual(admins(request).status_code,403)
        self.assertEqual(Client().post('/api/auth/signup',{}).status_code,404)
