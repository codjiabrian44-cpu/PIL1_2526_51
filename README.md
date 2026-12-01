# IFRI MentorLink (`PIL1_2526_51`)

Application web de mentorat académique et professionnel entre étudiants de l'IFRI — matching mentor/mentoré, gestion des compétences, séances de mentorat, messagerie et gestion de profils.

- **Site en ligne** : [https://mentorlink-ifri.vercel.app](https://mentorlink-ifri.vercel.app)
- **Dépôt GitHub** : [https://github.com/codjiabrian44-cpu/PIL1_2526_51](https://github.com/codjiabrian44-cpu/PIL1_2526_51)

## Stack technique

- **Backend** : Python 3.12, Django 4.2.13, Django REST Framework 3.15.2
- **Authentification** : JWT (`djangorestframework-simplejwt`)
- **Base de données** : PostgreSQL (Neon) via `psycopg2-binary`
- **CORS & Configuration** : `django-cors-headers`, `python-decouple`
- **Hébergement** : Vercel (`@vercel/python`) + Neon PostgreSQL

## Architecture du projet

```text
PIL1_2526_51/
├── backend-mentorlink/
│   ├── accounts/           # Authentification, inscription, profils utilisateurs
│   ├── matching/           # Algorithme et gestion du matching mentor/mentoré
│   ├── skills/             # Compétences et matières IFRI
│   ├── seances/            # Planification et suivi des séances de mentorat
│   ├── messagerie/         # Messagerie entre mentors et mentorés
│   ├── config/             # settings.py, urls.py, wsgi.py
│   ├── templates/          # Pages HTML (index, login, register, dashboard, matching, messages, session, profile, recover)
│   ├── manage.py
│   ├── requirements.txt
│   └── vercel.json
├── maquette/               # Maquettes statiques
├── mentorlink_schema.sql   # Schéma SQL PostgreSQL partagé + matières initiales
└── rapport.html            # Rapport du projet
```

## Installation en local

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r backend-mentorlink/requirements.txt
```

1. Configurez les variables d'environnement (`SECRET_KEY`, `DATABASE_URL` ou `DB_NAME`/`DB_USER`/`DB_PASSWORD`/`DB_HOST`/`DB_PORT`, `DEBUG=True`).
2. Appliquez le schéma SQL initial sur votre base PostgreSQL (`mentorlink_schema.sql`), puis les migrations Django :

```bash
python backend-mentorlink/manage.py migrate --fake-initial
```

3. Lancez le serveur de développement :

```bash
python backend-mentorlink/manage.py runserver
```

## Déploiement (Vercel + Neon)

- **Root Directory** sur Vercel : `backend-mentorlink`
- **Variables d'environnement** requises en production :
  - `DATABASE_URL` : URL de connexion PostgreSQL (avec `?sslmode=require`)
  - `SECRET_KEY` : clé secrète Django
  - `ALLOWED_HOSTS` (optionnel, défaut : `.vercel.app,localhost,127.0.0.1`)
