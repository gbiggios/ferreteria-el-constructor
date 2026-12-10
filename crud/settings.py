"""
Django settings for Ferretería 'El Constructor' CRUD project.
APTC106 - Taller de Desarrollo Web y Móvil (UNAB)
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# En producción la configuración vive en un archivo .env junto a manage.py (fuera de git).
# Lo crea deploy/pythonanywhere.sh; las variables ya definidas en el entorno tienen prioridad.
ARCHIVO_ENV = BASE_DIR / '.env'
if ARCHIVO_ENV.exists():
    for linea in ARCHIVO_ENV.read_text(encoding='utf-8').splitlines():
        if '=' in linea and not linea.lstrip().startswith('#'):
            clave, valor = linea.split('=', 1)
            os.environ.setdefault(clave.strip(), valor.strip())

DEBUG = os.environ.get('DJANGO_DEBUG', '1') == '1'

# En desarrollo hay una clave por defecto; en producción (DEBUG=0) es obligatorio definirla
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'ferreteria-el-constructor-secret-key-aptc106-unab-2026' if DEBUG else '')
if not SECRET_KEY:
    raise RuntimeError('Falta DJANGO_SECRET_KEY: es obligatoria con DJANGO_DEBUG=0.')

# Para probar la PWA desde un celular en la misma red: DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost,192.168.x.x
ALLOWED_HOSTS = os.environ.get('DJANGO_ALLOWED_HOSTS', '127.0.0.1,localhost').split(',')

# Orígenes HTTPS desde los que se aceptan formularios y POST de la API (ej: https://usuario.pythonanywhere.com)
CSRF_TRUSTED_ORIGINS = [o for o in os.environ.get('DJANGO_CSRF_TRUSTED_ORIGINS', '').split(',') if o]

if not DEBUG:
    # Producción detrás de HTTPS (ES4): cookies solo por HTTPS y redirección de http a https.
    # PythonAnywhere termina el TLS en su proxy y avisa el esquema original en X-Forwarded-Proto.
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 3600

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'widget_tweaks',
    'apps.ferreteria',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    # WhiteNoise sirve los estáticos (CSS, JS) en producción sin configurar un servidor web aparte
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'crud.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],  # las plantillas viven en apps/ferreteria/templates/ (APP_DIRS)
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'crud.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {'min_length': 4},
    },
]

LANGUAGE_CODE = 'es-cl'
TIME_ZONE = 'America/Santiago'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
# Los estáticos viven en apps/ferreteria/static/; los encuentra AppDirectoriesFinder (buscador por defecto de Django)
STATIC_ROOT = BASE_DIR / 'staticfiles'
STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'whitenoise.storage.CompressedStaticFilesStorage'},
}

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

LOGIN_URL = '/'
LOGIN_REDIRECT_URL = '/productos/'
LOGOUT_REDIRECT_URL = '/'
