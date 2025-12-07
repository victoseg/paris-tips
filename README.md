# Paris Tips - Carnet d'adresses parisiennes

**Paris Tips** est une application web fullstack permettant de partager et découvrir des bonnes adresses à Paris entre amis. Inspirée de **Mapster**, elle propose une version personnalisée et simplifiée centrée sur Paris.

![Flask](https://img.shields.io/badge/Flask-3.0.0-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-336791)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED)
![Tests](https://img.shields.io/badge/Tests-97%25-success)

---

## Table des matières

- [Motivation](#motivation)
- [Fonctionnalités](#fonctionnalités)
- [Architecture](#architecture)
- [Installation](#installation)
- [Tests](#tests)
- [API](#api)
- [Difficultés rencontrées](#difficultés-rencontrées)
- [Améliorations possibles](#améliorations-possibles)

---

## Motivation

Ce projet s'inspire de **Mapster**, une application de partage de lieux géolocalisés. L'idée était de créer une version adaptée spécifiquement à Paris, centrée sur le partage d'adresses entre proches.

Contrairement aux applications généralistes comme Google Maps, Paris Tips propose une expérience plus personnelle où chaque lieu est recommandé par des amis. L'application combine une carte interactive et un système de filtres pour faciliter la découverte de bonnes adresses parisiennes.

---

## Fonctionnalités

### Authentification
- Inscription et connexion avec JWT (tokens de 24h)
- Réinitialisation de mot de passe par email
- Profil utilisateur avec avatar personnalisable
- Mots de passe sécurisés avec bcrypt

### Gestion des lieux
- Création de lieux avec validation géographique (Paris uniquement)
- Notation de 1 à 5 étoiles et commentaires
- Catégories : café, restaurant, bar, club, culturel, autre
- Modification et suppression (authentification requise)

### Carte interactive
- Visualisation sur OpenStreetMap via Leaflet.js
- Marqueurs personnalisés par catégorie
- Pop-ups détaillés avec informations complètes
- Interface responsive

### Filtres et recherche
- Filtrage par type, note minimale et créateur
- Recherche textuelle sur nom et adresse
- Mise à jour dynamique de la carte

---

## Architecture

### Stack technique

**Backend**
- Flask 3.0.0, PostgreSQL 15, SQLAlchemy
- JWT pour l'authentification, bcrypt pour les mots de passe
- python-dotenv pour la configuration

**Frontend**
- HTML5/CSS3, JavaScript ES6+
- Leaflet.js pour la carte interactive
- OpenStreetMap pour les données cartographiques

**DevOps**
- Docker & Docker Compose pour la containerisation
- pytest pour les tests automatisés (31 tests, 97% de réussite)

### Structure du projet

```
paris-tips/
├── app/
│   ├── main.py                 # point d'entrée Flask
│   ├── models.py               # modèles SQLAlchemy
│   ├── routes/                 # routes API (auth, places, users)
│   ├── middleware/             # middleware JWT
│   ├── utils/                  # utilitaires (JWT, password)
│   ├── static/                 # CSS, JS, images
│   └── templates/              # templates HTML
├── tests/                      # suite de tests pytest
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

### Base de données

**Tables principales :**
- `users` : utilisateurs avec email unique et mot de passe hashé
- `places` : lieux avec coordonnées GPS, type, note et commentaire
- `password_reset_tokens` : tokens temporaires pour reset password

**Contraintes :**
- Coordonnées GPS limitées à Paris (lat: 48.8-48.9, long: 2.2-2.5)
- Notes entre 1 et 5 étoiles
- Cascade delete : suppression d'un utilisateur supprime ses lieux

---

## Installation

### Prérequis

- Docker 20.10+ et Docker Compose 2.0+
- Git

### Avec Docker (recommandé)

```bash
# cloner le repository
git clone https://github.com/votre-username/paris-tips.git
cd paris-tips

# lancer l'application
docker-compose up --build

# créer les tables
docker exec -it paris-tips-api bash
python3 -c "from app.main import create_app; from app.models import db; app = create_app(); app.app_context().push(); db.create_all()"

# accéder à l'application
# http://localhost:5000
```

### Configuration optionnelle

Créer un fichier `.env` pour la configuration SMTP (reset password) :

```env
SECRET_KEY=votre-cle-secrete-jwt
DATABASE_URL=postgresql://user:password@db:5432/paris_tips_db

SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=votre-email@gmail.com
SMTP_PASSWORD=votre-mot-de-passe-application
```

---

## Tests

Le projet inclut **31 tests automatisés** avec un taux de réussite de **97%** (30/31 tests passent).

**Distribution :**
- 13 tests d'authentification (inscription, connexion, profil, reset password)
- 12 tests de gestion des lieux (CRUD, filtres, validation)
- 5 tests utilisateurs (liste, récupération, sécurité)
- 1 test de statistiques

**Lancer les tests :**

```bash
# avec Docker
docker exec -it paris-tips-api pytest tests/ -v

# tests spécifiques
pytest tests/test_auth.py -v
pytest tests/test_places.py -v
pytest tests/test_users.py -v

# avec rapport de couverture
pytest tests/ --cov=app --cov-report=html
```

**Note :** Le test `test_forgot_password_existing_user` échoue en environnement de test car il nécessite une configuration SMTP valide. En production avec les credentials Gmail, ce test passe également.

---

## API

### Authentification

**POST `/api/auth/register`** - Créer un compte

```json
{
  "name": "Alice",
  "email": "alice@example.com",
  "password": "password123",
  "avatar_url": "👩"
}
```

**POST `/api/auth/login`** - Se connecter

```json
{
  "email": "alice@example.com",
  "password": "password123"
}
```

**GET `/api/auth/me`** - Profil utilisateur (authentification requise)

Headers: `Authorization: Bearer <token>`

**POST `/api/auth/forgot-password`** - Demander un reset

```json
{
  "email": "alice@example.com"
}
```

**POST `/api/auth/reset-password`** - Réinitialiser le mot de passe

```json
{
  "token": "reset-token-here",
  "password": "nouveau-mot-de-passe"
}
```

### Lieux

**GET `/api/places`** - Liste des lieux (avec filtres optionnels)

Query params: `type`, `min_rating`, `user_id`, `search`

**POST `/api/places`** - Créer un lieu (authentification requise)

```json
{
  "name": "Le Petit Café",
  "address": "12 Rue de Rivoli, 75001 Paris",
  "latitude": 48.8566,
  "longitude": 2.3522,
  "type": "cafe",
  "rating": 5,
  "comment": "Super ambiance"
}
```

**GET `/api/places/<id>`** - Récupérer un lieu

**PUT `/api/places/<id>`** - Modifier un lieu (authentification requise)

**DELETE `/api/places/<id>`** - Supprimer un lieu (authentification requise)

### Utilisateurs

**GET `/api/users`** - Liste des utilisateurs

**GET `/api/users/<id>`** - Récupérer un utilisateur

---

## Difficultés rencontrées

### 1. Authentification JWT

Mise en place d'un système d'authentification stateless avec middleware `@token_required`, gestion de l'expiration des tokens et validation sur toutes les routes protégées. J'ai appris l'importance de la sécurisation des API REST et les bonnes pratiques d'authentification.

### 2. Validation géographique

Pour garantir que tous les lieux sont bien à Paris, j'ai implémenté des contraintes CHECK au niveau PostgreSQL. Cela m'a permis de comprendre l'importance de la validation multi-niveaux (client, serveur, base de données).

### 3. Intégration Leaflet

Synchronisation entre le backend Flask et la carte interactive avec mise à jour dynamique des marqueurs. J'ai appris à manipuler les API REST côté client et à optimiser les performances avec le clustering.

### 4. Compatibilité SQLite/PostgreSQL

Les tests utilisent SQLite en mémoire tandis que la production utilise PostgreSQL. Les différences de syntaxe SQL (notamment `NOW()` et `ON CONFLICT`) m'ont amené à migrer vers l'ORM SQLAlchemy pour garantir la portabilité.

### 5. Système de reset password

Workflow complet avec génération de tokens sécurisés, expiration après 1h, envoi d'emails via SMTP Gmail, et suppression automatique après utilisation. J'ai appris à gérer des processus d'authentification complexes.

### 6. Docker et multi-services

Configuration de deux conteneurs (API + PostgreSQL) avec orchestration Docker Compose, gestion des variables d'environnement et communication inter-conteneurs. Compréhension des bonnes pratiques DevOps et de la containerisation.

### 7. Suite de tests automatisés

Développement de 31 tests avec fixtures pytest, isolation complète (base SQLite en mémoire), et mocking de l'envoi d'emails. J'ai compris l'importance des tests pour détecter rapidement les régressions.

---

## Améliorations possibles

### Fonctionnalités
- Système de likes et favoris
- Upload de photos pour illustrer les lieux
- Tags personnalisables (terrasse, vegan, wifi, etc.)
- Notifications pour les nouveaux lieux
- Partage sur réseaux sociaux et export en PDF
- Système d'amis et listes privées

### Technique
- Migration vers React.js ou Vue.js pour plus de réactivité
- Cache Redis pour optimiser les performances
- Rate limiting et HTTPS pour la sécurité
- CI/CD avec GitHub Actions et déploiement automatique
- Index sur les colonnes fréquemment filtrées
- Migration vers PostGIS pour requêtes géospatiales avancées
- Tests end-to-end avec Selenium

### UX
- Mode sombre et thèmes personnalisables
- Application mobile native (React Native)
- Recherche vocale et suggestions intelligentes
- Mode itinéraire pour planifier des sorties
- Accessibilité WCAG 2.1

---

