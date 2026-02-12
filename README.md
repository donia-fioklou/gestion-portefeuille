# Application de Portefeuille Électronique

Application fullstack de gestion de portefeuille électronique avec Django (backend) et Next.js (frontend).

## Prérequis

- Docker Desktop installé
- Docker Compose installé
- Git (pour cloner le projet)

## Installation et Démarrage

### 1. Cloner le projet

```bash
git clone <url-du-repo>
cd TP-FULLSTACK-FIOKLOU-DONIA
```

### 2. Configuration de l'environnement Backend

Créer un fichier `.env` dans le dossier `backend/` :

```env
# Database
DATABASE_NAME=wallet_db
DATABASE_USER=postgres
DATABASE_PASSWORD=votre_mot_de_passe_securise
DATABASE_HOST=db
DATABASE_PORT=5432

# Django
SECRET_KEY=votre_secret_key_django_tres_longue_et_securisee
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1,backend

# CORS
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

### 3. Démarrer tous les services avec Docker

Depuis la racine du projet :

```bash
# Construire et démarrer tous les services
docker-compose up --build

# Ou en mode détaché (en arrière-plan)
docker-compose up -d --build
```

### 4. Initialiser la base de données

Dans un nouveau terminal, exécuter les migrations :

```bash
# Appliquer les migrations
docker-compose exec backend python manage.py migrate

# Créer un super-agent via l'interface admin Django
docker-compose exec backend python manage.py createsuperuser
```

### 5. Accéder aux applications

- **Frontend (Next.js)** : http://localhost:3000
- **Backend API (Django)** : http://localhost:8000
- **Admin Django** : http://localhost:8000/admin
- **Documentation API (Swagger)** : http://localhost:8000/swagger

## Commandes Utiles

### Arrêter les services
```bash
docker-compose down
```

### Arrêter et supprimer les volumes (⚠️ supprime les données)
```bash
docker-compose down -v
```

### Voir les logs
```bash
# Tous les services
docker-compose logs -f

# Un service spécifique
docker-compose logs -f frontend
docker-compose logs -f backend
docker-compose logs -f db
```

### Reconstruire un service
```bash
docker-compose up -d --build frontend
docker-compose up -d --build backend
```

### Exécuter des commandes dans un conteneur
```bash
# Django management commands
docker-compose exec backend python manage.py <commande>

# Shell Python Django
docker-compose exec backend python manage.py shell

# Accès à la base de données PostgreSQL
docker-compose exec db psql -U postgres -d wallet_db
```

## Structure du Projet

```
TP-FULLSTACK-FIOKLOU-DONIA/
├── backend/                      # Django API
│   ├── agents/                   # App gestion des agents
│   ├── comptes/                  # App gestion des comptes et clients
│   ├── src/                      # Configuration Django
│   ├── Dockerfile
│   ├── requirements.txt
│   └── .env
├── frontend/
│   └── portfeuille_electronique/ # Next.js Frontend
│       ├── app/                  # Pages et composants Next.js
│       ├── Dockerfile
│       └── package.json
├── docker-compose.yml            # Orchestration des services
└── README.md
```

## Architecture

- **Backend** : Django 5.0 + Django REST Framework + JWT Authentication
- **Frontend** : Next.js 16.1 + React 19 + TypeScript + Tailwind CSS
- **Base de données** : PostgreSQL 15
- **Containerisation** : Docker + Docker Compose

## Fonctionnalités

### Authentification
- Système de super-agents et agents
- Connexion JWT avec refresh token
- Protection des routes

### Gestion des Clients
- Création de clients avec compte automatique
- Modification des informations clients
- Visualisation des détails clients
- Recherche et filtrage

### Gestion des Comptes
- Création automatique de compte à l'ouverture client
- Visualisation du solde
- Historique des transactions

### Opérations
- Dépôts sur les comptes
- Retraits avec validation du solde
- Historique des transactions en temps réel

## Développement

### Mode développement (sans Docker)

**Backend :**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

**Frontend :**
```bash
cd frontend/portfeuille_electronique
npm install
npm run dev
```

### Accès aux conteneurs en développement

Les volumes sont montés pour permettre le hot-reload :
- Modifications du backend : redémarrage automatique de Django
- Modifications du frontend : rechargement automatique de Next.js (en mode dev)

## Production

Pour un déploiement en production, modifier :

1. **Backend `.env`** :
   - `DEBUG=False`
   - Définir `SECRET_KEY` sécurisée
   - Configurer `ALLOWED_HOSTS`
   - Utiliser une base de données externe

2. **docker-compose.yml** :
   - Retirer les volumes de développement
   - Utiliser `command: gunicorn` pour le backend
   - Configurer un reverse proxy (nginx)

## Dépannage

### Le frontend ne peut pas se connecter au backend
- Vérifier que `NEXT_PUBLIC_API_URL` pointe vers `http://localhost:8000/api`
- Vérifier que CORS est correctement configuré dans Django

### Erreurs de migration
```bash
docker-compose exec backend python manage.py migrate --fake-initial
```

### Réinitialiser la base de données
```bash
docker-compose down -v
docker-compose up -d db
docker-compose exec backend python manage.py migrate
```

## Support

Pour toute question ou problème, créer une issue sur le repository Git.
