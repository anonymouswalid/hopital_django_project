# Système de gestion hospitalière

Application Django pour la gestion d'un établissement de santé.

## Objectifs
- Gestion des utilisateurs avec rôles
- Gestion des patients, médecins, rendez-vous et dossiers médicaux
- Authentification sécurisée et contrôles d'accès
- Base de données MySQL

## Installation
1. Créer un environnement Python.
2. Installer les dépendances :
   ```bash
   pip install -r requirements.txt
   ```
3. Créer la base de données MySQL `hospital_db` et l’utilisateur correspondant ou adapter les valeurs dans `hospital_project/settings.py`.

   Exemple :
   ```sql
   CREATE DATABASE hospital_db CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
   CREATE USER 'mysql_user'@'localhost' IDENTIFIED BY 'mysql_password';
   GRANT ALL PRIVILEGES ON hospital_db.* TO 'mysql_user'@'localhost';
   FLUSH PRIVILEGES;
   ```

4. Appliquer les migrations :
   ```bash
   python manage.py migrate
   ```
5. Créer un superutilisateur :
   ```bash
   python manage.py createsuperuser
   ```
6. Lancer le serveur :
   ```bash
   python manage.py runserver
   ```

## Structure
- `core/` : app principale
- `hospital_project/` : configuration Django
- `templates/` : templates HTML
