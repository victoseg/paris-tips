# Guide d'utilisation du script de seed

## Description

Le script `seed.py` remplit automatiquement la base de données avec des données de test réalistes :
- **4 utilisateurs** de test avec identifiants de connexion
- **20 lieux** parisiens authentiques (cafés, restaurants, bars, clubs, lieux culturels)
- Données géographiques réelles avec coordonnées GPS valides

## Utilisation

### Avec Docker (recommandé)

```bash
# Se connecter au conteneur de l'API
docker exec -it paris-tips-api bash

# Lancer le script de seed
python3 seed.py

# Ou en une seule ligne depuis l'hôte
docker exec -it paris-tips-api python3 seed.py
```

### Sans Docker

```bash
# Depuis la racine du projet
python3 seed.py
```

## Données créées

### Utilisateurs

Tous les utilisateurs ont le même mot de passe : `password123`

| Nom     | Email                  | Avatar | Nombre de lieux |
|---------|------------------------|--------|-----------------|
| Alice   | alice@example.com      | 👩     | 6               |
| Bob     | bob@example.com        | 👨     | 5               |
| Charlie | charlie@example.com    | 🧑     | 5               |
| Diana   | diana@example.com      | 👩‍🦰    | 4               |

### Lieux par catégorie

| Type       | Nombre |
|------------|--------|
| cafe       | 3      |
| restaurant | 4      |
| bar        | 3      |
| club       | 2      |
| culturel   | 5      |
| autre      | 3      |

**Total : 20 lieux**

### Exemples de lieux créés

**Cafés :**
- Café de Flore (Saint-Germain-des-Prés)
- Le Comptoir Général (Canal Saint-Martin)
- Café des Deux Moulins (Montmartre)

**Restaurants :**
- L'As du Fallafel (Le Marais)
- Bouillon Chartier (9ème arrondissement)
- Le Relais de l'Entrecôte (Champs-Élysées)
- Chez Janou (Le Marais)

**Bars :**
- Le Perchoir (rooftop avec vue panoramique)
- Candelaria (bar à cocktails caché)
- Le Syndicat (spiritueux français)

**Clubs :**
- Rex Club (scène électro)
- Concrete (péniche techno/house)

**Culturel :**
- Musée d'Orsay
- Centre Pompidou
- Sainte-Chapelle
- Parc des Buttes-Chaumont
- La Cinémathèque française

**Autres :**
- Marché des Enfants Rouges
- Shakespeare and Company
- Merci (concept store)

## Résultat attendu

```
Nettoyage de la base de données...
Création des utilisateurs...
✓ 4 utilisateurs créés
Création des lieux...
✓ 20 lieux créés

==================================================
BASE DE DONNÉES INITIALISÉE AVEC SUCCÈS
==================================================

Utilisateurs créés : 4
  - Alice (alice@example.com) : 6 lieux
  - Bob (bob@example.com) : 5 lieux
  - Charlie (charlie@example.com) : 5 lieux
  - Diana (diana@example.com) : 4 lieux

Lieux créés : 20
  - cafe : 3
  - restaurant : 4
  - bar : 3
  - club : 2
  - culturel : 5
  - autre : 3

==================================================
IDENTIFIANTS DE CONNEXION
==================================================

Vous pouvez vous connecter avec :
  Email: alice@example.com
  Mot de passe: password123

  Email: bob@example.com
  Mot de passe: password123

  Email: charlie@example.com
  Mot de passe: password123

  Email: diana@example.com
  Mot de passe: password123
```

## Remarques

- Le script **supprime toutes les données existantes** avant d'insérer les nouvelles données
- Toutes les coordonnées GPS sont valides et situées à Paris (respectent les contraintes CHECK)
- Les données sont réalistes et correspondent à de vrais lieux parisiens
- Idéal pour tester l'application, faire des démos, ou développer de nouvelles fonctionnalités

## Réinitialiser la base de données

Pour réinitialiser complètement la base de données et repartir des données de test :

```bash
#with docker
docker exec -it paris-tips-api python3 seed.py

#without Docker
python3 seed.py
```

## Troubleshooting

### Erreur "ModuleNotFoundError"

Assurez-vous que toutes les dépendances sont installées :
```bash
pip install -r requirements.txt --break-system-packages
```

### Erreur "No such table"

Créez d'abord les tables de la base de données :
```bash
python3 -c "from app.main import create_app; from app.models import db; app = create_app(); app.app_context().push(); db.create_all()"
```

### Erreur de connexion à la base de données

Vérifiez que PostgreSQL est démarré et que la variable `DATABASE_URL` est correctement configurée :
```bash
# verify Docker cont
docker ps

#verify ogs PostgreSQL
docker logs paris-tips-db
```