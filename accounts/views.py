import hashlib, json, secrets
from datetime import timedelta
from functools import wraps
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.password_validation import validate_password
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.utils import timezone
from django.db import transaction
from django.contrib.sessions.models import Session
from django.views.decorators.http import require_http_methods
from .models import User, AdminAccountAudit, ResetGrant
from .emails import send_account_email

def response(data=None,status=200): return JsonResponse(data or {},status=status)
def error(message,status=400): return response({'error':str(message)},status)
def body(request):
    try:
        data=json.loads(request.body or b'{}')
        if not isinstance(data,dict): raise ValueError()
        return data
    except (ValueError, UnicodeDecodeError): raise ValueError('Invalid JSON object')
def guard(role):
    def decorator(fn):
        @wraps(fn)
        def wrapped(request,*args,**kwargs):
            if not request.user.is_authenticated or not request.user.is_active or request.user.role != role or request.user.is_superuser or request.user.is_staff: return error('Forbidden',403)
            try: return fn(request,*args,**kwargs)
            except (ValueError,ValidationError) as e: return error('; '.join(e.messages) if isinstance(e,ValidationError) else str(e))
        return wrapped
    return decorator

def limited(request,key,limit=10):
    ip=request.META.get('REMOTE_ADDR','unknown')
    k='rl:'+hashlib.sha256((key+':'+ip).encode()).hexdigest()
    if cache.add(k,1,300): return False
    try: return cache.incr(k)>limit
    except ValueError: return True

def revoke_sessions(user):
    for session in Session.objects.filter(expire_date__gt=timezone.now()):
        if session.get_decoded().get('_auth_user_id') == str(user.pk): session.delete()

def issue(user):
    token=secrets.token_urlsafe(32)
    ResetGrant.objects.filter(user=user,used_at__isnull=True).update(used_at=timezone.now())
    ResetGrant.objects.create(user=user,token_hash=hashlib.sha256(token.encode()).hexdigest(),expires_at=timezone.now()+timedelta(hours=1))
    return '/reset/?token='+token

def session(request):
    u=request.user
    return response({'authenticated':u.is_authenticated,'role':u.role if u.is_authenticated else 'GUEST','username':u.username if u.is_authenticated else None,'csrfToken':get_token(request)})
@require_http_methods(['POST'])
def signin(request):
    if limited(request,'login'): return error('Too many attempts',429)
    try: d=body(request)
    except ValueError as e: return error(e)
    ident=str(d.get('username','')).strip()
    if '@' in ident:
        matched=User.objects.filter(email__iexact=ident,role='ADMIN').values_list('username',flat=True).first()
        ident=matched or ident
    u=authenticate(request,username=ident,password=d.get('password',''))
    if not u or u.is_superuser or u.is_staff: return error('Invalid credentials',403)
    login(request,u); return session(request)
@require_http_methods(['POST'])
def signout(request):
    logout(request); return response({'ok':True})
@require_http_methods(['POST'])
def password(request):
    if not request.user.is_authenticated: return error('Forbidden',403)
    try:
        d=body(request); u=request.user
        if not u.check_password(d.get('old_password','')): return error('Invalid password',403)
        p=d.get('new_password',''); validate_password(p,u)
        with transaction.atomic():
            u.set_password(p); u.save(); AdminAccountAudit.objects.create(actor=u,subject=u.username,action='change_password')
        update_session_auth_hash(request,u)
        return response({'ok':True})
    except (ValueError,ValidationError) as e: return error('; '.join(e.messages) if isinstance(e,ValidationError) else str(e))
@require_http_methods(['POST'])
def forgot(request):
    if limited(request,'forgot',5): return error('Too many attempts',429)
    try: d=body(request)
    except ValueError as e: return error(e)
    u=User.objects.filter(email__iexact=d.get('email',d.get('username','')),role='ADMIN',is_active=True).exclude(email='').first()
    if u and u.email:
        send_account_email(request,u,'forgot',issue(u))
    return response({'ok':True})
@require_http_methods(['POST'])
def reset(request):
    if limited(request,'reset',10): return error('Too many attempts',429)
    try:
        d=body(request); token=str(d.get('token','')); grant=ResetGrant.objects.select_related('user').filter(token_hash=hashlib.sha256(token.encode()).hexdigest(),used_at__isnull=True,expires_at__gt=timezone.now(),user__is_active=True).first()
        if not grant: return error('Invalid or expired token',400)
        p=d.get('password',''); validate_password(p,grant.user)
        from django.db import transaction
        with transaction.atomic():
            changed=ResetGrant.objects.filter(pk=grant.pk,used_at__isnull=True).update(used_at=timezone.now())
            if not changed: return error('Token already used',400)
            grant.user.set_password(p); grant.user.save(); AdminAccountAudit.objects.create(actor=grant.user,subject=grant.user.username,action='reset_password')
        return response({'ok':True})
    except (ValueError,ValidationError) as e: return error('; '.join(e.messages) if isinstance(e,ValidationError) else str(e))
@guard('SUPERADMIN')
@transaction.atomic
def admins(request,pk=None,action=None):
    if pk is None:
        if request.method=='GET': return response({'admins':list(User.objects.filter(role='ADMIN').values('id','username','email','is_active'))})
        if request.method!='POST': return error('Method not allowed',405)
        d=body(request); name=str(d.get('username','')).strip(); email=str(d.get('email','')).strip()
        if not name or name.lower()=='superadmin' or not email or set(d)-{'username','email'}: return error('Username and email are required')
        from django.core.validators import validate_email
        validate_email(email)
        if User.objects.filter(email__iexact=email).exists(): return error('Email already exists')
        if User.objects.filter(username__iexact=name).exists(): return error('Username already exists')
        u=User(username=name,email=email,role='ADMIN',created_by=request.user); u.set_unusable_password(); u.save()
        link=issue(u); AdminAccountAudit.objects.create(actor=request.user,subject=name,action='invite')
        sent=send_account_email(request,u,'invite',link)
        return response({'id':u.id,'invite_url':link,'email_sent':sent},201)
    u=User.objects.filter(pk=pk,role='ADMIN').first()
    if not u: return error('Not found',404)
    if action=='reset' and request.method=='POST':
        if not u.is_active: return error('Account inactive')
        link=issue(u); AdminAccountAudit.objects.create(actor=request.user,subject=u.username,action='reset')
        sent=send_account_email(request,u,'owner_reset',link)
        return response({'invite_url':link,'email_sent':sent})
    if request.method=='DELETE':
        d=body(request)
        if u.is_active and User.objects.filter(role='ADMIN',is_active=True).count()==1 and d.get('confirm_last_admin') is not True: return error('Confirm revocation of last active admin')
        revoke_sessions(u)
        if d.get('permanent') is True:
            uname=u.username; u.delete()
            AdminAccountAudit.objects.create(actor=request.user,subject=uname,action='delete'); return response({'ok':True,'deleted':True})
        u.is_active=False; u.set_unusable_password(); u.save(); ResetGrant.objects.filter(user=u,used_at__isnull=True).update(used_at=timezone.now())
        AdminAccountAudit.objects.create(actor=request.user,subject=u.username,action='revoke'); return response({'ok':True})
    if request.method=='PATCH':
        d=body(request)
        if set(d)-{'is_active','confirm_last_admin'} or not isinstance(d.get('is_active'),bool): return error('Only is_active may be changed')
        if not d['is_active'] and u.is_active and User.objects.filter(role='ADMIN',is_active=True).count()==1 and d.get('confirm_last_admin') is not True: return error('Confirm locking last active admin')
        if not d['is_active']: revoke_sessions(u)
        u.is_active=d['is_active']; u.save(update_fields=['is_active'])
        if not u.is_active: ResetGrant.objects.filter(user=u,used_at__isnull=True).update(used_at=timezone.now())
        AdminAccountAudit.objects.create(actor=request.user,subject=u.username,action='unlock' if u.is_active else 'lock'); return response({'ok':True})
    return error('Method not allowed',405)
