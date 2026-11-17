import importlib.util, os, secrets, sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
_env_file = BASE_DIR / '.env'
if _env_file.exists():
    for _line in _env_file.read_text(encoding='utf-8').splitlines():
        _line = _line.strip()
        if _line and not _line.startswith('#') and '=' in _line:
            _k, _v = _line.split('=', 1)
            os.environ.setdefault(_k.strip(), _v.strip().strip('"').strip("'"))
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY')
if not SECRET_KEY:
    if os.environ.get('DJANGO_DEBUG', '1') != '1': raise RuntimeError('Set DJANGO_SECRET_KEY in production')
    secret_file = BASE_DIR / '.django-secret'
    if not secret_file.exists():
        try:
            with secret_file.open('x', encoding='utf-8') as f: f.write(secrets.token_urlsafe(50))
        except FileExistsError: pass
    SECRET_KEY = secret_file.read_text(encoding='utf-8').strip()
DEBUG = os.environ.get('DJANGO_DEBUG', '1') == '1'
ALLOWED_HOSTS = os.environ.get('DJANGO_ALLOWED_HOSTS', 'localhost,127.0.0.1,testserver').split(',')
if os.environ.get('VERCEL') == '1' or os.environ.get('VERCEL_URL'):
    ALLOWED_HOSTS.append('.vercel.app')
CSRF_TRUSTED_ORIGINS = [o.strip() for o in os.environ.get('DJANGO_CSRF_TRUSTED_ORIGINS', '').split(',') if o.strip()]
if os.environ.get('VERCEL') == '1' or os.environ.get('VERCEL_URL'):
    CSRF_TRUSTED_ORIGINS.append('https://*.vercel.app')
INSTALLED_APPS = ['django.contrib.auth','django.contrib.contenttypes','django.contrib.sessions','django.contrib.messages','django.contrib.staticfiles','accounts','wayfinding']
MIDDLEWARE = ['django.middleware.security.SecurityMiddleware',*(['whitenoise.middleware.WhiteNoiseMiddleware'] if importlib.util.find_spec('whitenoise') else []),'django.contrib.sessions.middleware.SessionMiddleware','django.middleware.common.CommonMiddleware','django.middleware.csrf.CsrfViewMiddleware','django.contrib.auth.middleware.AuthenticationMiddleware','django.contrib.messages.middleware.MessageMiddleware']
ROOT_URLCONF = 'config.urls'
TEMPLATES = [{'BACKEND':'django.template.backends.django.DjangoTemplates','DIRS':[BASE_DIR/'templates'],'APP_DIRS':True,'OPTIONS':{'context_processors':['django.template.context_processors.request','django.contrib.auth.context_processors.auth']}}]
WSGI_APPLICATION = 'config.wsgi.application'
_is_testing = 'pytest' in sys.modules or 'test' in sys.argv or bool(os.environ.get('PYTEST_CURRENT_TEST'))
_db_url = None if (_is_testing and os.environ.get('USE_POSTGRES_IN_TESTS') != '1') else (os.environ.get('DATABASE_URL') or os.environ.get('POSTGRES_URL'))
if _db_url:
    import dj_database_url
    DATABASES = {'default': dj_database_url.parse(_db_url, conn_max_age=600, ssl_require=True)}
else:
    DATABASES = {'default':{'ENGINE':'django.db.backends.sqlite3','NAME':os.environ.get('WAYFINDING_DB', BASE_DIR/'db.sqlite3'),'OPTIONS':{'timeout':20}}}
AUTH_USER_MODEL = 'accounts.User'
AUTH_PASSWORD_VALIDATORS = [{'NAME':'django.contrib.auth.password_validation.MinimumLengthValidator','OPTIONS':{'min_length':10}},{'NAME':'django.contrib.auth.password_validation.CommonPasswordValidator'},{'NAME':'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'}]
STATIC_URL='/static/'
STATICFILES_DIRS=[BASE_DIR/'static']
STATIC_ROOT=BASE_DIR/'staticfiles'
WHITENOISE_USE_FINDERS=True
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'
USE_TZ=True
SESSION_COOKIE_HTTPONLY=True
SESSION_COOKIE_SAMESITE='Lax'
SESSION_COOKIE_AGE=3600
SESSION_SAVE_EVERY_REQUEST=True
CSRF_COOKIE_SAMESITE='Lax'
EMAIL_HOST=os.environ.get('EMAIL_HOST','smtp.gmail.com')
EMAIL_PORT=int(os.environ.get('EMAIL_PORT','587'))
EMAIL_USE_TLS=os.environ.get('EMAIL_USE_TLS','1')=='1'
EMAIL_HOST_USER=os.environ.get('EMAIL_HOST_USER','')
EMAIL_HOST_PASSWORD=os.environ.get('EMAIL_HOST_PASSWORD','')
DEFAULT_FROM_EMAIL=os.environ.get('DEFAULT_FROM_EMAIL', EMAIL_HOST_USER or 'noreply@indoor-wayfinding.local')
EMAIL_BACKEND=os.environ.get('EMAIL_BACKEND', 'django.core.mail.backends.smtp.EmailBackend' if (EMAIL_HOST_USER and EMAIL_HOST_PASSWORD) else 'django.core.mail.backends.locmem.EmailBackend')
PASSWORD_RESET_TIMEOUT=3600
DATA_UPLOAD_MAX_MEMORY_SIZE=50*1024*1024
FILE_UPLOAD_MAX_MEMORY_SIZE=50*1024*1024

SESSION_COOKIE_SECURE = os.environ.get('DJANGO_SECURE_COOKIES', '0') == '1'
CSRF_COOKIE_SECURE = SESSION_COOKIE_SECURE
