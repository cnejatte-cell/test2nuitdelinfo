# 🌱 Oh les beaux boutons

Application web mobile qui motive à protéger l'environnement : chaque geste écolo
(vélo, tri, douche courte, repas végétarien…) est un **beau bouton** rond et coloré
à presser. On gagne des points, on monte de niveau (Graine → Pousse → Arbuste →
Arbre → Forêt → Gardien·ne de la Terre), on débloque des badges et on se compare
à la communauté.

- **Backend** : Django 5 + Django REST Framework (authentification par token)
- **Frontend** : React 18 + Vite, icônes [Lucide](https://lucide.dev) (aucune image)
- **Base de données** : PostgreSQL 16

## Démarrage rapide (Docker)

```bash
docker compose up --build
```

- Application : http://localhost:5173
- API : http://localhost:8000/api/
- Admin Django : http://localhost:8000/admin/ (créer un admin : `docker compose exec backend python manage.py createsuperuser`)

Compte de démo : **demo / demo1234** (5 autres membres fictifs alimentent le classement).

## Démarrage sans Docker

**1. PostgreSQL**
```sql
CREATE USER beauxboutons WITH PASSWORD 'beauxboutons';
CREATE DATABASE beauxboutons OWNER beauxboutons;
```

**2. Backend**
```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows : .venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations eco
python manage.py migrate
python manage.py seed          # activités, badges, compte demo
python manage.py runserver
```

Variables d'environnement possibles : `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`,
`POSTGRES_HOST`, `POSTGRES_PORT`, `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `CORS_ALLOWED_ORIGINS`.

**3. Frontend**
```bash
cd frontend
npm install
npm run dev        # http://localhost:5173 (proxy /api → localhost:8000)
```

## Écrans

| Écran | Contenu |
|---|---|
| Connexion | Logo-bouton animé, bulles d'icônes flottantes, connexion / inscription |
| Accueil | Niveau avec anneau de progression, points, série de jours, CO₂ évité, **défi du jour**, stats de la communauté, dernières actions |
| Boutons | Les 27 beaux boutons, filtrables par catégorie, barre « faits aujourd'hui », animation d'éclatement + « +20 » à chaque appui |
| Badges | 12 badges (points, actions, séries, catégories) avec progression |
| Classement | Podium animé + liste |
| Profil | Choix de l'avatar (icône + couleur), prénom, statistiques, déconnexion |

Une même activité compte **une fois par jour** (anti-triche). Montées de niveau et nouveaux
badges déclenchent une fenêtre de fête avec confettis.

## API

| Méthode | URL | Description |
|---|---|---|
| POST | `/api/auth/register/` | `{username, password, first_name}` → `{token}` |
| POST | `/api/auth/login/` | `{username, password}` → `{token}` |
| GET / PATCH | `/api/me/` | Profil, niveau, série, CO₂ |
| GET | `/api/categories/` | Catégories |
| GET | `/api/activities/?category=<slug>` | Activités (+ `done_today`) |
| POST | `/api/activities/<id>/complete/` | Appuyer sur le bouton |
| GET | `/api/completions/` | Mes 50 dernières actions |
| GET | `/api/badges/` | Badges avec `unlocked` / `progress` |
| GET | `/api/daily-challenge/` | Défi du jour |
| GET | `/api/leaderboard/` | Top 20 |
| GET | `/api/stats/` | Stats globales (public) |

En-tête d'authentification : `Authorization: Token <token>`.

## Personnaliser

- Ajouter des activités / badges : via l'admin Django ou `backend/eco/management/commands/seed.py`.
- Le champ `icon` accepte n'importe quel nom d'icône Lucide en PascalCase (ex. `Bike`, `TreePine`, `Recycle`).
- Les couleurs et le style sont dans `frontend/src/styles.css`.
