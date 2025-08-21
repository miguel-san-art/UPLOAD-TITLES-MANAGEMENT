#!/bin/bash

# 🚀 Script d'installation automatique pour ART Telecom Titles Manager
# Compatible Linux et macOS

set -e  # Arrêter en cas d'erreur

echo "🚀 Installation automatique d'ART Telecom Titles Manager"
echo "=================================================="

# Couleurs pour l'affichage
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Fonction pour afficher les messages
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Vérifier les prérequis
check_prerequisites() {
    print_status "Vérification des prérequis..."
    
    # Vérifier Python
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
        print_success "Python trouvé: $PYTHON_VERSION"
    else
        print_error "Python 3 n'est pas installé. Veuillez l'installer d'abord."
        exit 1
    fi
    
    # Vérifier pip
    if command -v pip3 &> /dev/null; then
        print_success "pip3 trouvé"
    else
        print_error "pip3 n'est pas installé. Veuillez l'installer d'abord."
        exit 1
    fi
    
    # Vérifier Node.js
    if command -v node &> /dev/null; then
        NODE_VERSION=$(node --version)
        print_success "Node.js trouvé: $NODE_VERSION"
    else
        print_error "Node.js n'est pas installé. Veuillez l'installer d'abord."
        exit 1
    fi
    
    # Vérifier npm
    if command -v npm &> /dev/null; then
        NPM_VERSION=$(npm --version)
        print_success "npm trouvé: $NPM_VERSION"
    else
        print_error "npm n'est pas installé. Veuillez l'installer d'abord."
        exit 1
    fi
}

# Configuration du backend Django
setup_backend() {
    print_status "Configuration du backend Django..."
    
    cd backend_django
    
    # Créer l'environnement virtuel
    if [ ! -d "venv" ]; then
        print_status "Création de l'environnement virtuel Python..."
        python3 -m venv venv
    fi
    
    # Activer l'environnement virtuel
    print_status "Activation de l'environnement virtuel..."
    source venv/bin/activate
    
    # Installer les dépendances
    print_status "Installation des dépendances Python..."
    pip install -r requirements.txt
    
    # Créer le fichier .env s'il n'existe pas
    if [ ! -f ".env" ]; then
        print_status "Création du fichier de configuration .env..."
        cat > .env << EOF
# Configuration de l'environnement Django
SECRET_KEY=django-insecure-art-telecom-secret-key-2024
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Configuration JWT
JWT_ACCESS_TOKEN_LIFETIME=1
JWT_REFRESH_TOKEN_LIFETIME=7

# Configuration des fichiers
MAX_UPLOAD_SIZE=10485760

# Configuration CORS
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000,http://localhost:8000,http://127.0.0.1:8000
EOF
        print_success "Fichier .env créé"
    fi
    
    # Créer le répertoire logs
    mkdir -p logs
    
    # Créer et appliquer les migrations
    print_status "Configuration de la base de données..."
    python manage.py makemigrations
    python manage.py migrate
    
    # Créer un superutilisateur par défaut
    print_status "Création du superutilisateur par défaut..."
    echo "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.create_superuser('admin', 'admin@arttelecom.cm', 'admin123') if not User.objects.filter(username='admin').exists() else None" | python manage.py shell
    
    # Initialiser la base avec des données de test
    print_status "Initialisation de la base de données avec des données de test..."
    python manage.py setup_test_data
    
    print_success "Backend Django configuré avec succès !"
    
    cd ..
}

# Configuration du frontend
setup_frontend() {
    print_status "Configuration du frontend..."
    
    # Installer les dépendances Node.js
    print_status "Installation des dépendances Node.js..."
    npm install
    
    # Compiler les styles CSS
    print_status "Compilation des styles CSS..."
    npm run build:css
    
    print_success "Frontend configuré avec succès !"
}

# Créer les scripts de démarrage
create_startup_scripts() {
    print_status "Création des scripts de démarrage..."
    
    # Script pour démarrer le backend
    cat > start_backend.sh << 'EOF'
#!/bin/bash
cd "$(dirname "$0")/backend_django"
source venv/bin/activate
echo "🚀 Démarrage du backend Django..."
echo "📡 Serveur accessible sur: http://localhost:8000"
echo "🔑 Admin Django: http://localhost:8000/admin"
echo "👤 Utilisateur: admin"
echo "🔐 Mot de passe: admin123"
echo ""
echo "Appuyez sur Ctrl+C pour arrêter le serveur"
python manage.py runserver
EOF
    
    # Script pour démarrer le frontend
    cat > start_frontend.sh << 'EOF'
#!/bin/bash
cd "$(dirname "$0")"
echo "🎨 Démarrage du frontend..."
echo "🌐 Interface accessible sur: http://localhost:3000"
echo ""
echo "Appuyez sur Ctrl+C pour arrêter le serveur"
npm run dev
EOF
    
    # Script pour tout démarrer
    cat > start_all.sh << 'EOF'
#!/bin/bash
cd "$(dirname "$0")"
echo "🚀 Démarrage complet d'ART Telecom Titles Manager..."
echo "=================================================="

# Démarrer le backend en arrière-plan
echo "📡 Démarrage du backend Django..."
cd backend_django
source venv/bin/activate
python manage.py runserver > ../logs/backend.log 2>&1 &
BACKEND_PID=$!
cd ..

# Attendre que le backend soit prêt
echo "⏳ Attente du démarrage du backend..."
sleep 5

# Démarrer le frontend
echo "🎨 Démarrage du frontend..."
npm run dev > logs/frontend.log 2>&1 &
FRONTEND_PID=$!

echo ""
echo "✅ Système démarré avec succès !"
echo "📡 Backend: http://localhost:8000"
echo "🌐 Frontend: http://localhost:3000"
echo "🔑 Admin: http://localhost:8000/admin (admin/admin123)"
echo ""
echo "📋 Logs disponibles dans le dossier logs/"
echo "🛑 Pour arrêter: pkill -f 'python manage.py runserver' && pkill -f 'npm run dev'"
echo ""

# Attendre l'interruption
trap "echo '🛑 Arrêt du système...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" INT
wait
EOF
    
    # Rendre les scripts exécutables
    chmod +x start_backend.sh start_frontend.sh start_all.sh
    
    print_success "Scripts de démarrage créés !"
}

# Créer le dossier logs
create_logs_directory() {
    mkdir -p logs
    print_success "Dossier logs créé"
}

# Afficher les informations finales
show_final_info() {
    echo ""
    echo "🎉 Installation terminée avec succès !"
    echo "====================================="
    echo ""
    echo "📁 Structure du projet:"
    echo "   ├── backend_django/     # Backend Django"
    echo "   ├── pages/             # Pages HTML"
    echo "   ├── css/               # Styles CSS"
    echo "   ├── logs/              # Fichiers de logs"
    echo "   └── scripts/           # Scripts de démarrage"
    echo ""
    echo "🚀 Pour démarrer le système:"
    echo "   • Tout démarrer: ./start_all.sh"
    echo "   • Backend uniquement: ./start_backend.sh"
    echo "   • Frontend uniquement: ./start_frontend.sh"
    echo ""
    echo "🔑 Comptes de test disponibles:"
    echo "   • Admin: admin / admin123"
    echo "   • Personnel: personnel / personnel123"
    echo "   • Opérateur: operateur / operateur123"
    echo "   • Utilisateur: user / user123"
    echo ""
    echo "🌐 Accès:"
    echo "   • Frontend: http://localhost:3000"
    echo "   • Backend API: http://localhost:8000/api/"
    echo "   • Admin Django: http://localhost:8000/admin/"
    echo ""
    echo "📚 Documentation complète: README_COMPLET.md"
    echo ""
    print_success "Système prêt à l'utilisation !"
}

# Fonction principale
main() {
    echo "🚀 Démarrage de l'installation..."
    
    # Vérifier les prérequis
    check_prerequisites
    
    # Configuration du backend
    setup_backend
    
    # Configuration du frontend
    setup_frontend
    
    # Créer les scripts de démarrage
    create_startup_scripts
    
    # Créer le dossier logs
    create_logs_directory
    
    # Afficher les informations finales
    show_final_info
}

# Exécuter la fonction principale
main "$@"