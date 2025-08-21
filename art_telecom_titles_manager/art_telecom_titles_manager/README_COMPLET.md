# 🚀 ART Telecom - Gestionnaire de Demandes de Titres

## 📋 Description du Projet

Ce projet est un système complet de gestion des demandes de titres de télécommunications pour l'ART (Agence de Régulation des Télécommunications). Il permet aux utilisateurs de soumettre, traiter et valider des demandes de titres avec un système de rôles et de permissions.

## ✨ Fonctionnalités Principales

### 🔐 Authentification et Rôles
- **Système JWT** sécurisé pour l'authentification
- **4 rôles utilisateurs** :
  - **Administrateur** : Accès complet au système
  - **Personnel d'entreprise** : Gestion des demandes et validation
  - **Opérateur** : Soumission de demandes pour son entreprise
  - **Utilisateur** : Consultation et suivi des demandes

### 📝 Gestion des Demandes
- **Création de demandes** avec formulaire complet
- **Upload de documents** (PDF, DOC, images)
- **Suivi des statuts** : En attente → En cours → Validée/Refusée
- **Système de priorités** : Basse, Normale, Haute, Urgente
- **Commentaires internes** et notes de suivi

### 🎯 Validation Automatique
- **Validation des demandes** par le personnel
- **Création automatique de titres** lors de la validation
- **Synchronisation en temps réel** avec la liste des titres

### 📊 Tableau de Bord
- **Statistiques en temps réel** des demandes
- **Filtres avancés** par statut, priorité, opérateur
- **Recherche textuelle** dans les demandes
- **Pagination** pour une navigation fluide

## 🛠️ Architecture Technique

### Backend (Django + DRF)
- **Framework** : Django 4.2.7 + Django REST Framework
- **Base de données** : SQLite (développement) / PostgreSQL (production)
- **Authentification** : JWT avec `djangorestframework-simplejwt`
- **API REST** : Endpoints complets pour toutes les fonctionnalités
- **Gestion des fichiers** : Upload sécurisé avec validation

### Frontend (HTML + CSS + JavaScript)
- **Interface** : HTML5 moderne avec Tailwind CSS
- **Responsive** : Design adaptatif pour tous les écrans
- **JavaScript ES6+** : Code moderne et maintenable
- **Modals et formulaires** : Interface utilisateur intuitive

### Sécurité
- **JWT sécurisé** avec rotation des tokens
- **Validation des permissions** par rôle
- **Protection CSRF** et validation des entrées
- **Gestion sécurisée des fichiers** uploadés

## 📁 Structure du Projet

```
art_telecom_titles_manager/
├── backend_django/                 # Backend Django
│   ├── art_telecom/               # Configuration principale
│   │   ├── settings.py            # Paramètres Django
│   │   ├── urls.py                # URLs principales
│   │   └── wsgi.py                # Configuration WSGI
│   ├── titles/                    # Application principale
│   │   ├── models.py              # Modèles de données
│   │   ├── views.py               # Vues et API
│   │   ├── serializers.py         # Sérialiseurs DRF
│   │   ├── admin.py               # Interface d'administration
│   │   ├── urls.py                # URLs de l'API
│   │   └── management/            # Commandes de gestion
│   ├── manage.py                  # Script de gestion Django
│   ├── requirements.txt            # Dépendances Python
│   └── .env                       # Variables d'environnement
├── pages/                         # Pages HTML du frontend
│   ├── requests_management.html   # Page de gestion des demandes
│   ├── login_authentication.html  # Page de connexion
│   ├── dashboard_overview.html    # Tableau de bord
│   └── ...                        # Autres pages existantes
├── css/                           # Styles CSS
├── js/                            # Scripts JavaScript
├── package.json                    # Dépendances Node.js
└── README_COMPLET.md              # Ce fichier
```

## 🚀 Installation et Configuration

### Prérequis
- **Python 3.8+** installé sur votre système
- **Node.js 14+** et npm pour le frontend
- **Git** pour cloner le projet

### Étape 1 : Cloner le Projet
```bash
git clone <url-du-repo>
cd art_telecom_titles_manager/art_telecom_titles_manager
```

### Étape 2 : Configuration du Backend

#### 2.1 Créer l'environnement virtuel Python
```bash
cd backend_django
python -m venv venv

# Activer l'environnement virtuel
# Sur Windows :
venv\Scripts\activate
# Sur macOS/Linux :
source venv/bin/activate
```

#### 2.2 Installer les dépendances Python
```bash
pip install -r requirements.txt
```

#### 2.3 Configurer l'environnement
```bash
# Copier le fichier de configuration
cp .env.example .env
# Éditer le fichier .env selon vos besoins
```

#### 2.4 Créer et configurer la base de données
```bash
# Créer les migrations
python manage.py makemigrations

# Appliquer les migrations
python manage.py migrate

# Créer un superutilisateur (optionnel)
python manage.py createsuperuser

# Initialiser la base avec des données de test
python manage.py setup_test_data
```

#### 2.5 Lancer le serveur Django
```bash
python manage.py runserver
```

Le backend sera accessible sur `http://localhost:8000`

### Étape 3 : Configuration du Frontend

#### 3.1 Installer les dépendances Node.js
```bash
# Retourner au répertoire racine
cd ..
npm install
```

#### 3.2 Compiler les styles CSS
```bash
npm run build:css
```

#### 3.3 Lancer le serveur de développement
```bash
npm run dev
```

Le frontend sera accessible sur `http://localhost:3000`

## 🔑 Comptes de Test

Après avoir exécuté `python manage.py setup_test_data`, vous aurez accès à ces comptes :

| Utilisateur | Mot de passe | Rôle | Accès |
|-------------|--------------|------|-------|
| `admin` | `admin123` | Administrateur | Accès complet |
| `personnel` | `personnel123` | Personnel | Gestion des demandes |
| `operateur` | `operateur123` | Opérateur | Soumission de demandes |
| `user` | `user123` | Utilisateur | Consultation uniquement |

## 📱 Utilisation du Système

### 1. Connexion
1. Ouvrez `http://localhost:3000` dans votre navigateur
2. Cliquez sur "Continue to Login"
3. Connectez-vous avec l'un des comptes de test

### 2. Accès à la Gestion des Demandes
- **Personnel et Admin** : Accès direct à la page "Gestion des Demandes"
- **Autres rôles** : Accès limité selon les permissions

### 3. Créer une Nouvelle Demande
1. Cliquez sur "Nouvelle demande"
2. Remplissez le formulaire avec :
   - Titre de la demande
   - Opérateur concerné
   - Type de service
   - Région
   - Description détaillée
   - Documents joints (optionnel)
3. Cliquez sur "Créer la demande"

### 4. Traiter une Demande
1. **Mettre en cours** : Changer le statut de "En attente" à "En cours"
2. **Valider** : Approuver la demande (crée automatiquement un titre)
3. **Refuser** : Rejeter avec une raison

### 5. Suivi des Demandes
- **Filtres** : Par statut, priorité, opérateur
- **Recherche** : Texte libre dans les demandes
- **Pagination** : Navigation entre les pages de résultats

## 🔧 Configuration Avancée

### Base de Données Production
Pour utiliser PostgreSQL en production, modifiez `settings.py` :

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'art_telecom_db',
        'USER': 'your_username',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### Configuration JWT
Modifiez les paramètres JWT dans `settings.py` :

```python
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=24),  # 24h en production
    'REFRESH_TOKEN_LIFETIME': timedelta(days=30),  # 30 jours
    # ... autres paramètres
}
```

### Gestion des Fichiers
- **Taille maximale** : Configurée dans `settings.py` (10MB par défaut)
- **Types autorisés** : PDF, DOC, DOCX, JPG, PNG
- **Stockage** : Local par défaut, configurable pour S3 ou autre

## 🚨 Dépannage

### Problèmes Courants

#### 1. Erreur de Migration
```bash
# Supprimer la base et recréer
rm db.sqlite3
python manage.py migrate
python manage.py setup_test_data
```

#### 2. Erreur CORS
Vérifiez que `django-cors-headers` est installé et configuré dans `settings.py`

#### 3. Erreur JWT
Vérifiez que `djangorestframework-simplejwt` est installé et configuré

#### 4. Problème de Ports
- Backend : Changez le port dans `python manage.py runserver 8001`
- Frontend : Modifiez l'URL de l'API dans `requests_management.html`

### Logs et Debug
```bash
# Voir les logs Django
tail -f backend_django/logs/django.log

# Mode debug
# Modifiez DEBUG=True dans .env
```

## 📈 Fonctionnalités Futures

### Phase 2 (Prévue)
- [ ] **Notifications en temps réel** avec WebSockets
- [ ] **Workflow automatisé** avec étapes de validation
- [ ] **Export PDF** des demandes et titres
- [ ] **API GraphQL** pour des requêtes plus flexibles

### Phase 3 (Prévue)
- [ ] **Application mobile** React Native
- [ ] **Intégration SMS/Email** pour les notifications
- [ ] **Tableau de bord avancé** avec graphiques
- [ ] **Système de rapports** automatisés

## 🤝 Contribution

### Développement
1. Fork le projet
2. Créez une branche feature : `git checkout -b feature/nouvelle-fonctionnalite`
3. Committez vos changements : `git commit -am 'Ajout nouvelle fonctionnalité'`
4. Poussez vers la branche : `git push origin feature/nouvelle-fonctionnalite`
5. Créez une Pull Request

### Standards de Code
- **Python** : PEP 8, docstrings en français
- **JavaScript** : ES6+, commentaires en français
- **CSS** : BEM methodology, responsive design
- **Git** : Messages de commit en français

## 📞 Support

### Documentation
- **API** : `http://localhost:8000/api/` (avec DRF browsable API)
- **Admin Django** : `http://localhost:8000/admin/`

### Contact
- **Email** : support@arttelecom.cm
- **Documentation** : [Wiki du projet]
- **Issues** : [GitHub Issues]

## 📄 Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

## 🙏 Remerciements

- **Django** : Framework web Python
- **Tailwind CSS** : Framework CSS utilitaire
- **Font Awesome** : Icônes vectorielles
- **ART Telecom** : Agence de régulation des télécommunications

---

**🎯 Objectif** : Simplifier et automatiser la gestion des demandes de titres de télécommunications pour une meilleure efficacité opérationnelle.

**🚀 Statut** : Version 1.0 - Prête pour la production