# 📋 GUIDE D'INTÉGRATION - APP SESSIONS

## Pour: Brian (Lead Backend Django)

---

## 📁 STRUCTURE DES FICHIERS

```
backend-mentorlink/
├── config/
│   ├── settings.py       ← MODIFIER
│   ├── urls.py           ← MODIFIER
│   └── wsgi.py
├── sessions/             ← NOUVELLE APP
│   ├── __init__.py
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   ├── apps.py
│   ├── tests.py
│   └── migrations/       ← Créé automatiquement
├── messaging/
├── reviews/
├── manage.py
└── ...
```

---

## 🎯 ÉTAPE 1: COPIER LES FICHIERS

**Créer le dossier `sessions/`:**

```bash
# À la racine du projet
mkdir backend-mentorlink/sessions
```

**Copier les 6 fichiers:**

```
sessions/__init__.py          ← Renommer de sessions_init.py
sessions/models.py            ← Copier sessions_models.py
sessions/serializers.py       ← Copier sessions_serializers.py
sessions/views.py             ← Copier sessions_views.py
sessions/urls.py              ← Copier sessions_urls.py
sessions/admin.py             ← Copier sessions_admin.py
```

---

## ⚙️ ÉTAPE 2: CONFIGURER SETTINGS.PY

**Fichier:** `config/settings.py`

**Ajouter dans `INSTALLED_APPS`:**

```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Apps tierces
    'rest_framework',
    'corsheaders',
    
    # Nos apps
    'sessions',          # ← AJOUTER CETTE LIGNE
    'messaging',         # (si elle existe déjà)
    'reviews',           # (si elle existe déjà)
]
```

---

## 🔗 ÉTAPE 3: CONFIGURER URLS.PY

**Fichier:** `config/urls.py`

**Ajouter l'include:**

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('sessions.urls')),  # ← AJOUTER CETTE LIGNE
    # path('api/', include('messaging.urls')),  # (si elle existe déjà)
]
```

---

## 🗄️ ÉTAPE 4: CRÉER LA BASE DE DONNÉES

**Important:** La table `sessions` existe déjà dans Supabase grâce au schéma SQL.

**Option A — Django crée sa propre migration (recommandé):**

```bash
# Créer la migration
python manage.py makemigrations sessions

# Appliquer (sans conflit car la table existe déjà)
python manage.py migrate sessions
```

**Option B — Si la table existe déjà dans Supabase:**

```bash
# Utiliser --fake-initial pour ignorer l'existence de la table
python manage.py migrate sessions --fake-initial
```

✅ **Vérifier:** Aller dans Django admin → Sessions, vérifier qu'il n'y a pas d'erreur.

---

## 🧪 ÉTAPE 5: TESTER LOCALEMENT

### Lancer le serveur

```bash
python manage.py runserver
```

### Test 1: Créer une session

```bash
curl -X POST http://localhost:8000/api/sessions/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "mentor_id": 1,
    "skill_id": 3,
    "format": "en_ligne",
    "date_heure": "2026-06-20T14:00:00",
    "duree": 60,
    "sujet": "Python avancé - Decorateurs",
    "lien_reunion": "https://meet.google.com/xxx-yyy-zzz"
  }'
```

**Réponse attendue (201):**
```json
{
  "id": 1,
  "mentor": {
    "id": 1,
    "prenom": "Jean",
    "nom": "Dupont",
    "photo_profil": null,
    "filiere": "GL",
    "niveau": "L3"
  },
  "mentore": {
    "id": 2,
    "prenom": "Marie",
    "nom": "Durand",
    "photo_profil": null,
    "filiere": "IA",
    "niveau": "L1"
  },
  "skill": {
    "id": 3,
    "nom": "Programmation Python"
  },
  "format": "en_ligne",
  "date_heure": "2026-06-20T14:00:00",
  "duree": 60,
  "statut": "en_attente",
  "sujet": "Python avancé - Decorateurs",
  "lien_reunion": "https://meet.google.com/xxx-yyy-zzz",
  "lieu": null,
  "created_at": "2026-06-08T10:00:00",
  "statut_label": "En attente de confirmation",
  "est_a_venir": true
}
```

### Test 2: Lister mes sessions

```bash
curl -X GET http://localhost:8000/api/sessions/ \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Test 3: Confirmer une session (seul le mentor)

```bash
curl -X PATCH http://localhost:8000/api/sessions/1/ \
  -H "Authorization: Bearer MENTOR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"statut": "confirmee"}'
```

### Test 4: Annuler une session (seul le mentoré)

```bash
curl -X PATCH http://localhost:8000/api/sessions/1/ \
  -H "Authorization: Bearer MENTEE_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"statut": "annulee"}'
```

---

## 🛡️ RÈGLES MÉTIER IMPLÉMENTÉES

### 1. Seul le mentoré peut annuler
```python
if nouveau_statut == 'annulee' and session.mentore != user:
    raise PermissionDenied("Seul le mentoré peut annuler cette session.")
```

### 2. Seul le mentor peut confirmer
```python
if nouveau_statut == 'confirmee' and session.mentor != user:
    raise PermissionDenied("Seul le mentor peut confirmer une session.")
```

### 3. Seul le mentor peut terminer
```python
if nouveau_statut == 'terminee' and session.mentor != user:
    raise PermissionDenied("Seul le mentor peut marquer comme terminée.")
```

### 4. Transitions d'état valides
```
en_attente → confirmee ou annulee
confirmee → annulee ou terminee
annulee → (terminal)
terminee → (terminal)
```

---

## 📊 ENDPOINTS API FINAUX

### Liste + Création

```
GET    /api/sessions/
POST   /api/sessions/
```

**Paramètres GET:**
- `?statut=confirmee` (filter par statut)
- `?statut=en_attente`
- `?statut=annulee`
- `?statut=terminee`

**Payload POST:**
```json
{
  "mentor_id": 1,
  "skill_id": 3,
  "format": "en_ligne|presentiel",
  "date_heure": "2026-06-20T14:00:00",
  "duree": 60,
  "sujet": "Optionnel",
  "lien_reunion": "Requis si format=en_ligne",
  "lieu": "Requis si format=presentiel"
}
```

### Détail + Modification

```
GET   /api/sessions/{id}/
PATCH /api/sessions/{id}/
```

**Payload PATCH:**
```json
{
  "statut": "confirmee|annulee|terminee"
}
```

---

## 🏛️ DJANGO ADMIN

Accès à l'interface d'administration:

```bash
# Créer un superuser si besoin
python manage.py createsuperuser

# Puis aller sur
http://localhost:8000/admin/
```

**Vous verrez:**
- Vue admin des sessions
- Filtres par statut, format, date
- Recherche par sujet, mentor, mentoré
- Statut affiché avec couleurs

---

## ✅ CHECKLIST D'INTÉGRATION

```
✅ Copier les 6 fichiers dans sessions/
✅ Ajouter 'sessions' dans INSTALLED_APPS
✅ Ajouter path('api/', include('sessions.urls')) dans urls.py
✅ Exécuter python manage.py makemigrations sessions
✅ Exécuter python manage.py migrate sessions
✅ Vérifier Django admin fonctionne
✅ Tester les 4 endpoints avec curl
✅ Vérifier les règles métier
✅ C'est bon! 🎉
```

---

## 🐛 PROBLÈMES COURANTS

### ❌ "No such table: sessions"

**Solution:** Exécuter `python manage.py migrate sessions`

### ❌ ImportError: No module named 'sessions'

**Solution:** Ajouter `'sessions'` dans `INSTALLED_APPS`

### ❌ "PermissionDenied: Seul le mentoré peut..."

**Correct!** C'est la règle métier qui fonctionne. Utiliser le bon token JWT.

### ❌ "Skill matching query does not exist"

**Solution:** Vérifier que `skill_id` existe dans la table `skills`

---

## 📞 QUESTIONS?

**Q: Comment tester avec Postman?**
A: Importer la collection JSON (voir exemple dans INTEGRATION.md)

**Q: Faut-il des tests unitaires?**
A: Oui! Voir `sessions/tests.py`

**Q: Comment implémenter les notifications?**
A: Ajouter dans `views.py` lors de `perform_create()` ou `update()`

---

## 🚀 RÉSUMÉ

1. ✅ Copier les 6 fichiers
2. ✅ Configurer settings.py + urls.py
3. ✅ Exécuter les migrations
4. ✅ Tester
5. ✅ C'est bon!

**Durée estimée:** 30 minutes

---

**Bonne chance! 🚀 N'hésite pas à poser des questions!**

*App Sessions pour IFRI MentorLink 2025-2026*
