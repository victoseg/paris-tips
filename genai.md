# Utilisation de l'IA Générative - Paris Tips

## Contexte

Ce document décrit l'utilisation de l'intelligence artificielle générative (Claude et ChatGPT) dans le développement du projet.


## Ce que l'IA m'a aidé à faire

### 1. Debugging et résolution de problèmes techniques

L'IA m'a principalement aidé à identifier et résoudre des bugs complexes :

- **Compatibilité SQLite/PostgreSQL** : Migration du SQL brut vers l'ORM SQLAlchemy pour éviter les problèmes de portabilité entre les bases de données de test et de production
- **Authentification JWT** : Résolution de problèmes liés à la vérification des tokens et au middleware `@token_required`
- **Contraintes de base de données** : Implémentation correcte des contraintes CHECK pour valider les coordonnées GPS (Paris uniquement)
- **Configuration Docker** : Aide sur la configuration de docker-compose.yml et la communication entre conteneurs

### 2. Tests automatisés

- **Structure des tests** : Génération de la structure de base avec pytest et les fixtures (conftest.py)
- **Couverture des tests** : Création des 31 tests couvrant l'authentification, les lieux, et les utilisateurs
- **Mocking** : Configuration du mock pour l'envoi d'emails dans les tests (problème de compatibilité SMTP)

### 3. Script de seed

- **Génération du script** : Création du fichier seed.py avec la structure de base
- **Données de test** : Suggestion de lieux parisiens réalistes (que j'ai validés et adaptés)

### 4. Documentation

- **Structure du README** : Aide à la structuration du README.md avec les sections appropriées
- **Documentation technique** : Rédaction des sections techniques (installation, API endpoints)
- **Commentaires de code** : Nettoyage et uniformisation des commentaires en anglais

### 5. Optimisations CSS et JavaScript

- **Positionnement des éléments** : Aide sur le positionnement du logo et des panneaux
- **Gradient et couleurs** : Extraction et application des couleurs du logo dans tout le CSS
- **Corrections de bugs frontend** : Résolution de problèmes d'affichage et d'interaction

## Problèmes résolus avec l'IA

1. **Fonction NOW() incompatible avec SQLite**
   - Problème : Les tests échouaient car NOW() n'existe pas en SQLite
   - Solution : Remplacement par datetime.utcnow() côté Python avec l'ORM

2. **Status codes incorrects dans l'API**
   - Problème : Les routes renvoyaient 200 au lieu de 201, 400 au lieu de 401
   - Solution : Correction systématique des codes HTTP

3. **Modèle PasswordResetToken manquant**
   - Problème : Table password_reset_tokens inexistante
   - Solution : Ajout du modèle dans models.py

4. **Routes CRUD incomplètes**
   - Problème : Certaines routes manquantes (GET by ID, PUT, DELETE)
   - Solution : Implémentation complète du CRUD avec authentification


## Apprentissages

Grâce à l'utilisation de l'IA, j'ai appris :

- Les meilleures pratiques pour structurer une application Flask
- L'importance d'utiliser un ORM pour la portabilité entre bases de données
- Les techniques de tests avec pytest (fixtures, mocking, isolation)
- La configuration de Docker et docker-compose
- Les contraintes de validation au niveau base de données
- L'authentification stateless avec JWT

## Réflexion critique

### Avantages

- Gain de temps significatif sur le debugging
- Apprentissage accéléré de nouvelles technologies
- Génération rapide de tests exhaustifs
- Documentation structurée et complète

### Limites

- L'IA propose parfois du code non adapté au contexte
- Nécessité de toujours vérifier et comprendre le code suggéré
- Certaines solutions nécessitent plusieurs itérations

