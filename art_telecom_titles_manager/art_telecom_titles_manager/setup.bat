@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

REM 🚀 Script d'installation automatique pour ART Telecom Titles Manager
REM Compatible Windows

echo 🚀 Installation automatique d'ART Telecom Titles Manager
echo ==================================================

REM Vérifier les prérequis
echo [INFO] Vérification des prérequis...

REM Vérifier Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python n'est pas installé. Veuillez l'installer d'abord.
    pause
    exit /b 1
)
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [SUCCESS] Python trouvé: %PYTHON_VERSION%

REM Vérifier pip
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] pip n'est pas installé. Veuillez l'installer d'abord.
    pause
    exit /b 1
)
echo [SUCCESS] pip trouvé

REM Vérifier Node.js
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Node.js n'est pas installé. Veuillez l'installer d'abord.
    pause
    exit /b 1
)
for /f %%i in ('node --version') do set NODE_VERSION=%%i
echo [SUCCESS] Node.js trouvé: %NODE_VERSION%

REM Vérifier npm
npm --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] npm n'est pas installé. Veuillez l'installer d'abord.
    pause
    exit /b 1
)
for /f %%i in ('npm --version') do set NPM_VERSION=%%i
echo [SUCCESS] npm trouvé: %NPM_VERSION%

echo.
echo [INFO] Configuration du backend Django...

REM Aller dans le dossier backend
cd backend_django

REM Créer l'environnement virtuel
if not exist "venv" (
    echo [INFO] Création de l'environnement virtuel Python...
    python -m venv venv
)

REM Activer l'environnement virtuel
echo [INFO] Activation de l'environnement virtuel...
call venv\Scripts\activate.bat

REM Installer les dépendances
echo [INFO] Installation des dépendances Python...
pip install -r requirements.txt

REM Créer le fichier .env s'il n'existe pas
if not exist ".env" (
    echo [INFO] Création du fichier de configuration .env...
    (
        echo # Configuration de l'environnement Django
        echo SECRET_KEY=django-insecure-art-telecom-secret-key-2024
        echo DEBUG=True
        echo ALLOWED_HOSTS=localhost,127.0.0.1
        echo.
        echo # Configuration JWT
        echo JWT_ACCESS_TOKEN_LIFETIME=1
        echo JWT_REFRESH_TOKEN_LIFETIME=7
        echo.
        echo # Configuration des fichiers
        echo MAX_UPLOAD_SIZE=10485760
        echo.
        echo # Configuration CORS
        echo CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000,http://localhost:8000,http://127.0.0.1:8000
    ) > .env
    echo [SUCCESS] Fichier .env créé
)

REM Créer le répertoire logs
if not exist "logs" mkdir logs

REM Créer et appliquer les migrations
echo [INFO] Configuration de la base de données...
python manage.py makemigrations
python manage.py migrate

REM Créer un superutilisateur par défaut
echo [INFO] Création du superutilisateur par défaut...
echo from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.create_superuser('admin', 'admin@arttelecom.cm', 'admin123') if not User.objects.filter(username='admin').exists() else None | python manage.py shell

REM Initialiser la base avec des données de test
echo [INFO] Initialisation de la base de données avec des données de test...
python manage.py setup_test_data

echo [SUCCESS] Backend Django configuré avec succès !

REM Retourner au répertoire racine
cd ..

echo.
echo [INFO] Configuration du frontend...

REM Installer les dépendances Node.js
echo [INFO] Installation des dépendances Node.js...
npm install

REM Compiler les styles CSS
echo [INFO] Compilation des styles CSS...
npm run build:css

echo [SUCCESS] Frontend configuré avec succès !

echo.
echo [INFO] Création des scripts de démarrage...

REM Script pour démarrer le backend
(
    echo @echo off
    echo cd /d "%%~dp0backend_django"
    echo call venv\Scripts\activate.bat
    echo echo 🚀 Démarrage du backend Django...
    echo echo 📡 Serveur accessible sur: http://localhost:8000
    echo echo 🔑 Admin Django: http://localhost:8000/admin
    echo echo 👤 Utilisateur: admin
    echo echo 🔐 Mot de passe: admin123
    echo echo.
    echo echo Appuyez sur Ctrl+C pour arrêter le serveur
    echo python manage.py runserver
    echo pause
) > start_backend.bat

REM Script pour démarrer le frontend
(
    echo @echo off
    echo cd /d "%%~dp0"
    echo echo 🎨 Démarrage du frontend...
    echo echo 🌐 Interface accessible sur: http://localhost:3000
    echo echo.
    echo echo Appuyez sur Ctrl+C pour arrêter le serveur
    echo npm run dev
    echo pause
) > start_frontend.bat

REM Script pour tout démarrer
(
    echo @echo off
    echo cd /d "%%~dp0"
    echo echo 🚀 Démarrage complet d'ART Telecom Titles Manager...
    echo echo ==================================================
    echo.
    echo echo 📡 Démarrage du backend Django...
    echo start "Backend Django" cmd /k "cd /d "%%~dp0backend_django" ^& call venv\Scripts\activate.bat ^& python manage.py runserver"
    echo.
    echo echo ⏳ Attente du démarrage du backend...
    echo timeout /t 5 /nobreak ^>nul
    echo.
    echo echo 🎨 Démarrage du frontend...
    echo start "Frontend" cmd /k "cd /d "%%~dp0" ^& npm run dev"
    echo.
    echo echo ✅ Système démarré avec succès !
    echo echo 📡 Backend: http://localhost:8000
    echo echo 🌐 Frontend: http://localhost:3000
    echo echo 🔑 Admin: http://localhost:8000/admin ^(admin/admin123^)
    echo echo.
    echo echo 🛑 Fermez les fenêtres de commande pour arrêter les serveurs
    echo echo.
    echo pause
) > start_all.bat

echo [SUCCESS] Scripts de démarrage créés !

REM Créer le dossier logs
if not exist "logs" mkdir logs
echo [SUCCESS] Dossier logs créé

echo.
echo 🎉 Installation terminée avec succès !
echo =====================================
echo.
echo 📁 Structure du projet:
echo    ├── backend_django     # Backend Django
echo    ├── pages             # Pages HTML
echo    ├── css               # Styles CSS
echo    ├── logs              # Fichiers de logs
echo    └── scripts           # Scripts de démarrage
echo.
echo 🚀 Pour démarrer le système:
echo    • Tout démarrer: start_all.bat
echo    • Backend uniquement: start_backend.bat
echo    • Frontend uniquement: start_frontend.bat
echo.
echo 🔑 Comptes de test disponibles:
echo    • Admin: admin / admin123
echo    • Personnel: personnel / personnel123
echo    • Opérateur: operateur / operateur123
echo    • Utilisateur: user / user123
echo.
echo 🌐 Accès:
echo    • Frontend: http://localhost:3000
echo    • Backend API: http://localhost:8000/api/
echo    • Admin Django: http://localhost:8000/admin/
echo.
echo 📚 Documentation complète: README_COMPLET.md
echo.
echo [SUCCESS] Système prêt à l'utilisation !
echo.
pause