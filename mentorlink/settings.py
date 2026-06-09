from pathlib import Path
from datetime import timedelta
from decouple import config  # Lit les variables depuis le fichier .env

# ─────────────────────────────────────────────
# CHEMINS DE BASE
# ─────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent

# ─────────────────────────────────────────────
# SÉCURITÉ (les valeurs viennent du fichier .env)
# ─────────────────────────────────────────────
SECRET_KEY = config('SECRET_KEY')
DEBUG = config('DEBUG', default=False, cast=bool)
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost').split(',')

# ─────────────────────────────────────────────
# APPLICATIONS INSTALLÉES
# ─────────────────────────────────────────────
INSTALLED_APPS = [
    # Apps Django standard
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Librairies tierces
    'rest_framework',            # Pour créer des APIs REST
    'rest_framework_simplejwt',  # Pour l'authentification par token JWT
    'rest_framework_simplejwt.token_blacklist',
    'corsheaders',               # Pour autoriser le frontend à appeler l'API

    # NOS APPLICATIONS
    'accounts',                  # Notre module Auth + Profils
    'matching',                  # Module Matching + Messagerie
]

# ─────────────────────────────────────────────
# MIDDLEWARE (couches de traitement des requêtes)
# ─────────────────────────────────────────────
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'corsheaders.middleware.CorsMiddleware',  # DOIT être avant CommonMiddleware
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'mentorlink.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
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

WSGI_APPLICATION = 'mentorlink.wsgi.application'

# ─────────────────────────────────────────────
# BASE DE DONNÉES PostgreSQL
# ─────────────────────────────────────────────
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME':     config('DB_NAME'),
        'USER':     config('DB_USER'),
        'PASSWORD': config('DB_PASSWORD'),
        'HOST':     config('DB_HOST', default='localhost'),
        'PORT':     config('DB_PORT', default='5432'),
    }
}

# ─────────────────────────────────────────────
# MODÈLE UTILISATEUR PERSONNALISÉ
# ─────────────────────────────────────────────
# On dit à Django d'utiliser NOTRE modèle User au lieu du modèle par défaut
AUTH_USER_MODEL = 'accounts.User'

# ─────────────────────────────────────────────
# VALIDATION DES MOTS DE PASSE
# ─────────────────────────────────────────────
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ─────────────────────────────────────────────
# INTERNATIONALISATION
# ─────────────────────────────────────────────
LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = 'Africa/Porto-Novo'
USE_I18N = True
USE_TZ = True

# ─────────────────────────────────────────────
# FICHIERS STATIQUES ET MÉDIAS
# ─────────────────────────────────────────────
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

# MEDIA = fichiers uploadés par les utilisateurs (ex: photos de profil)
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ─────────────────────────────────────────────
# CONFIGURATION DJANGO REST FRAMEWORK (DRF)
# ─────────────────────────────────────────────
REST_FRAMEWORK = {
    # Par défaut : authentification JWT
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ),
    # Par défaut : toute route nécessite d'être connecté
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
}

# ─────────────────────────────────────────────
# CONFIGURATION JWT (JSON Web Token)
# ─────────────────────────────────────────────
# Le JWT est une "carte d'identité numérique" temporaire.
# Après connexion, le frontend reçoit ce token et l'envoie
# avec chaque requête pour prouver son identité.
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=2),   # Le token expire après 2h
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),   # Le refresh token dure 7 jours
    'ROTATE_REFRESH_TOKENS': True,
    'AUTH_HEADER_TYPES': ('Bearer',),
}

# ─────────────────────────────────────────────
# CORS — Autorisation du Frontend
# ─────────────────────────────────────────────
# CORS permet au navigateur d'envoyer des requêtes depuis
# le frontend (port 5500) vers le backend (port 8000)
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:5500",   # Live Server VS Code
    "http://127.0.0.1:5500",
    "http://localhost:8080",
]
CORS_ALLOW_CREDENTIALS = True