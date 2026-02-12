# Backend - Portefeuille Électronique

API Django REST avec PostgreSQL pour la gestion de portefeuilles électroniques.

## Installation avec Docker

### Prérequis
- Docker Desktop installé et démarré

### Étapes d'installation

**1. Créer le fichier `.env`** dans le dossier `backend/` :

```env
DATABASE_NAME=wallet_db
DATABASE_USER=postgres
DATABASE_PASSWORD=postgres123
DATABASE_HOST=db
DATABASE_PORT=5432

SECRET_KEY=django-insecure-change-this-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0

CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

**2. Démarrer les services** :

```bash
cd backend
docker-compose up -d --build
```

**3. Initialiser la base de données** :

```bash
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
```

**4. Créer un super-agent** :

- Ouvrir http://localhost:8000/admin/
- Se connecter avec le superuser créé
- creer un user
- Aller dans **Agents** → **Ajouter**
- Remplir les champs 
- les identifiant du user de l'agent seront utiliser pour se connecter sur le front




### Accès

- **API** : http://localhost:8000/api/
- **Documentation Swagger** : http://localhost:8000/swagger/
- **Admin Django** : http://localhost:8000/admin/

### Commandes utiles

```bash
# Voir les logs
docker-compose logs -f

# Arrêter les services
docker-compose down

# Redémarrer
docker-compose restart
```

## Fonctionnalités

- ✅ Authentification JWT (super-agents et agents)
- ✅ Gestion des clients avec compte automatique
- ✅ Opérations : dépôts et retraits
- ✅ Historique des transactions
- ✅ Validation d'unicité (email, téléphone, pièce d'identité)

