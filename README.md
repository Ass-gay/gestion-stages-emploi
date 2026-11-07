# Plateforme de Gestion des Stages et des Offres d’Emploi

## 1. Présentation du projet

Cette application web a été développée avec **Python** et **Django**. Elle permet de gérer des comptes étudiants et entreprises, de publier des offres de stage ou d’emploi, de déposer et suivre des candidatures, ainsi que de gérer des notifications.

## 2. Technologies utilisées

- Python
- Django 6.1.2
- SQLite par défaut (base de données locale)
- HTML, CSS et JavaScript pour les pages de l’application
- WhiteNoise pour la gestion des fichiers statiques

Les dépendances Python sont listées dans `requirements.txt`.

## 3. Prérequis

Avant l’installation, vérifier que les éléments suivants sont disponibles :

- Python installé (le projet a été préparé avec Python 3.14.6 dans l’environnement de développement d’origine) ;
- pip, installé avec Python ;
- un terminal (PowerShell ou Invite de commandes sous Windows) ;
- un éditeur de code, par exemple Visual Studio Code (facultatif, mais recommandé).

Vérifier les installations :

```powershell
python --version
python -m pip --version
```

## 4. Récupérer et ouvrir le projet

1. Télécharger l’archive ZIP du code source.
2. Extraire son contenu dans un dossier de votre choix, par exemple `GestionStagesEmploi`.
3. Ouvrir ce dossier dans Visual Studio Code ou dans un terminal.
4. Vérifier que le fichier `manage.py` et le dossier `requirements.txt` se trouvent à la racine du projet.

Dans PowerShell, se placer dans le dossier du projet, par exemple :

```powershell
cd chemin\vers\GestionStagesEmploi
```

Remplacer `chemin\vers\GestionStagesEmploi` par le chemin réel du dossier sur l’ordinateur.

## 5. Créer et activer l’environnement virtuel

Créer un environnement virtuel :

```powershell
python -m venv .venv
```

L’activer dans PowerShell :

```powershell
.\.venv\Scripts\Activate.ps1
```

Si PowerShell bloque l’activation à cause de la stratégie d’exécution, ouvrir une Invite de commandes (cmd) dans le dossier du projet et exécuter :

```cmd
.venv\Scripts\activate.bat
```

Lorsque l’environnement est actif, le nom `(.venv)` apparaît généralement au début de la ligne du terminal.

## 6. Installer les dépendances

Mettre pip à jour (facultatif) :

```powershell
python -m pip install --upgrade pip
```

Installer les bibliothèques du projet :

```powershell
python -m pip install -r requirements.txt
```

## 7. Configurer les variables d’environnement

Le projet lit ses paramètres depuis un fichier `.env` placé à la racine, au même niveau que `manage.py`. L’archive du code source ne contient pas ce fichier : il faut le créer localement.

Générer une clé secrète Django :

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Créer ensuite un fichier nommé `.env` et y placer les paramètres suivants. Remplacer `COLLER_ICI_LA_CLE_GENEREE` par la clé produite à l’étape précédente :

```env
SECRET_KEY=COLLER_ICI_LA_CLE_GENEREE
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

Pour l’installation locale, ne pas définir `DATABASE_URL` : l’application utilisera alors SQLite et créera/utilisera le fichier `db.sqlite3` à la racine du projet.

**Important :** ne pas publier ni transmettre le fichier `.env`, car il contient une clé secrète. Pour un déploiement sur un serveur, `DEBUG` doit être désactivé et les paramètres de sécurité et d’hébergement doivent être configurés correctement.

## 8. Préparer la base de données

Dans le terminal où l’environnement virtuel est activé, exécuter :

```powershell
python manage.py migrate
```

Cette commande applique les migrations Django et crée les tables nécessaires dans la base de données configurée (SQLite par défaut).

Pour créer un compte administrateur permettant d’accéder à l’administration Django :

```powershell
python manage.py createsuperuser
```

Suivre les questions affichées dans le terminal pour définir le nom d’utilisateur, l’adresse e-mail si demandée et le mot de passe.

## 9. Vérifier la configuration et démarrer l’application

Vérifier la configuration du projet :

```powershell
python manage.py check
```

Démarrer le serveur de développement :

```powershell
python manage.py runserver
```

Ouvrir ensuite un navigateur et accéder à :

- Accueil : http://127.0.0.1:8000/
- Liste des offres : http://127.0.0.1:8000/offres/
- Inscription : http://127.0.0.1:8000/inscription/
- Connexion : http://127.0.0.1:8000/connexion/
- Administration Django : http://127.0.0.1:8000/administration/

Pour arrêter le serveur, retourner dans le terminal et appuyer sur `CTRL + C`.

## 10. Principales fonctionnalités présentes dans le projet

- Inscription et connexion des étudiants et des entreprises ;
- consultation des offres de stage et d’emploi ;
- création et gestion des offres par les entreprises ;
- dépôt et suivi des candidatures par les étudiants ;
- consultation des candidatures reçues par les entreprises et mise à jour de leur statut ;
- notifications liées aux candidatures ;
- espaces et fonctionnalités de gestion réservés à l’administration ;
- formulaire de contact.

## 11. Structure générale du projet

```text
GestionStagesEmploi/
│
├── config/              # Configuration générale du projet Django
├── comptes/             # Comptes, profils étudiants et entreprises
├── offres/              # Gestion des offres de stage et d’emploi
├── candidatures/        # Candidatures et notifications
├── templates/           # Modèles HTML des pages
├── static/              # Fichiers CSS, JavaScript et images
├── manage.py            # Commande de gestion du projet Django
└── requirements.txt     # Dépendances Python du projet
```

Le fichier `db.sqlite3` est créé localement après l’exécution des migrations si SQLite est utilisé. Il n’est pas inclus dans l’archive de code source nettoyée.

## 12. Dépannage courant

### La commande `python` n’est pas reconnue

Vérifier l’installation de Python et son ajout au PATH de Windows. Fermer puis rouvrir le terminal après une modification du PATH. Selon l’installation, la commande `py` peut également être disponible.

### Le module Django ou une dépendance est introuvable

Vérifier que l’environnement virtuel est activé, puis réinstaller les dépendances :

```powershell
python -m pip install -r requirements.txt
```

### Erreur indiquant que `SECRET_KEY` est absent

Vérifier que le fichier `.env` se trouve à la racine, au même niveau que `manage.py`, et qu’il contient une valeur pour `SECRET_KEY`.

### Le serveur redirige vers HTTPS en local

Pour le lancement local décrit dans ce guide, vérifier que le fichier `.env` contient bien :

```env
DEBUG=True
```

Puis arrêter et relancer le serveur.

### Les changements de modèles ne sont pas pris en compte

Après une modification des modèles, créer puis appliquer les migrations :

```powershell
python manage.py makemigrations
python manage.py migrate
```

## 13. Remarques

- Ce guide décrit le lancement local du projet avec SQLite, qui est la base de données utilisée par défaut lorsque `DATABASE_URL` n’est pas défini.
- Les tests automatisés des applications ne sont pas détaillés ici : les fichiers `tests.py` du code source contiennent actuellement les fichiers de base Django, sans cas de test métier rédigés.
- Le serveur lancé avec `runserver` est un serveur de développement. Il ne doit pas être utilisé comme serveur de production.
