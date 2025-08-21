from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from titles.models import ServiceType, Operator, TelecomTitle, TitleRequest, RequestDocument, RequestComment

User = get_user_model()


class Command(BaseCommand):
    help = 'Initialise la base de données avec des données de test pour ART Telecom'

    def handle(self, *args, **options):
        self.stdout.write('🚀 Initialisation de la base de données ART Telecom...')
        
        # Créer les types de service
        self.stdout.write('📋 Création des types de service...')
        service_types = self.create_service_types()
        
        # Créer les opérateurs
        self.stdout.write('🏢 Création des opérateurs...')
        operators = self.create_operators()
        
        # Créer les utilisateurs
        self.stdout.write('👥 Création des utilisateurs...')
        users = self.create_users()
        
        # Créer les titres existants
        self.stdout.write('📜 Création des titres existants...')
        titles = self.create_titles(operators, service_types)
        
        # Créer les demandes de titres
        self.stdout.write('📝 Création des demandes de titres...')
        requests = self.create_title_requests(operators, service_types, users)
        
        # Créer les documents et commentaires
        self.stdout.write('📎 Création des documents et commentaires...')
        self.create_documents_and_comments(requests, users)
        
        self.stdout.write(
            self.style.SUCCESS(
                f'✅ Base de données initialisée avec succès !\n'
                f'   - {len(service_types)} types de service\n'
                f'   - {len(operators)} opérateurs\n'
                f'   - {len(users)} utilisateurs\n'
                f'   - {len(titles)} titres existants\n'
                f'   - {len(requests)} demandes de titres\n'
                f'   - Documents et commentaires associés'
            )
        )
        
        # Afficher les informations de connexion
        self.stdout.write('\n🔑 Informations de connexion :')
        self.stdout.write('   Admin: admin / admin123')
        self.stdout.write('   Personnel: personnel / personnel123')
        self.stdout.write('   Opérateur: operateur / operateur123')
        self.stdout.write('   Utilisateur: user / user123')

    def create_service_types(self):
        """Crée les types de service de base"""
        service_types_data = [
            {
                'name': 'Téléphonie mobile',
                'description': 'Services de téléphonie mobile 2G, 3G, 4G, 5G'
            },
            {
                'name': 'Internet fixe',
                'description': 'Services d\'accès Internet haut débit fixe'
            },
            {
                'name': 'Téléphonie fixe',
                'description': 'Services de téléphonie fixe traditionnelle'
            },
            {
                'name': 'Diffusion TV',
                'description': 'Services de diffusion de télévision'
            },
            {
                'name': 'Radio',
                'description': 'Services de diffusion radiophonique'
            },
            {
                'name': 'Satellite',
                'description': 'Services de communication par satellite'
            }
        ]
        
        service_types = []
        for data in service_types_data:
            service_type, created = ServiceType.objects.get_or_create(
                name=data['name'],
                defaults=data
            )
            if created:
                self.stdout.write(f'   ✅ Créé: {service_type.name}')
            service_types.append(service_type)
        
        return service_types

    def create_operators(self):
        """Crée les opérateurs de base"""
        operators_data = [
            {
                'name': 'MTN Cameroun',
                'region': 'Tout le Cameroun',
                'contact_email': 'contact@mtn.cm',
                'contact_phone': '+237 222 22 22 22'
            },
            {
                'name': 'Orange Cameroun',
                'region': 'Tout le Cameroun',
                'contact_email': 'contact@orange.cm',
                'contact_phone': '+237 233 33 33 33'
            },
            {
                'name': 'Camtel',
                'region': 'Tout le Cameroun',
                'contact_email': 'contact@camtel.cm',
                'contact_phone': '+237 244 44 44 44'
            },
            {
                'name': 'Nexttel',
                'region': 'Tout le Cameroun',
                'contact_email': 'contact@nexttel.cm',
                'contact_phone': '+237 255 55 55 55'
            },
            {
                'name': 'Canal+ Cameroun',
                'region': 'Tout le Cameroun',
                'contact_email': 'contact@canalplus.cm',
                'contact_phone': '+237 266 66 66 66'
            }
        ]
        
        operators = []
        for data in operators_data:
            operator, created = Operator.objects.get_or_create(
                name=data['name'],
                defaults=data
            )
            if created:
                self.stdout.write(f'   ✅ Créé: {operator.name}')
            operators.append(operator)
        
        return operators

    def create_users(self):
        """Crée les utilisateurs de base"""
        users_data = [
            {
                'username': 'admin',
                'email': 'admin@arttelecom.cm',
                'first_name': 'Administrateur',
                'last_name': 'Système',
                'role': 'admin',
                'department': 'IT',
                'is_staff': True,
                'is_superuser': True
            },
            {
                'username': 'personnel',
                'email': 'personnel@arttelecom.cm',
                'first_name': 'Jean',
                'last_name': 'Dupont',
                'role': 'personnel',
                'department': 'Gestion des titres',
                'phone': '+237 611 11 11 11'
            },
            {
                'username': 'operateur',
                'email': 'operateur@mtn.cm',
                'first_name': 'Marie',
                'last_name': 'Martin',
                'role': 'operateur',
                'department': 'MTN Cameroun',
                'phone': '+237 622 22 22 22'
            },
            {
                'username': 'user',
                'email': 'user@example.cm',
                'first_name': 'Pierre',
                'last_name': 'Durand',
                'role': 'utilisateur',
                'department': 'Public',
                'phone': '+237 633 33 33 33'
            }
        ]
        
        users = []
        for data in users_data:
            user, created = User.objects.get_or_create(
                username=data['username'],
                defaults=data
            )
            if created:
                user.set_password(f"{data['username']}123")
                user.save()
                self.stdout.write(f'   ✅ Créé: {user.username} ({user.get_role_display()})')
            users.append(user)
        
        return users

    def create_titles(self, operators, service_types, count=20):
        """Crée des titres existants"""
        titles = []
        statuses = ['actif', 'actif', 'actif', 'expiré', 'suspendu']  # Plus d'actifs
        
        for i in range(count):
            operator = operators[i % len(operators)]
            service_type = service_types[i % len(service_types)]
            status = statuses[i % len(statuses)]
            
            # Dates aléatoires
            issue_date = timezone.now().date() - timedelta(days=i * 30)
            expiry_date = issue_date + timedelta(days=365)
            
            title, created = TelecomTitle.objects.get_or_create(
                title_number=f"TIT-{timezone.now().year}-{i+1:04d}",
                defaults={
                    'operator': operator,
                    'service_type': service_type,
                    'frequency_range': f"{800 + i * 50}-{850 + i * 50} MHz",
                    'region': f"Région {i % 10 + 1}",
                    'issue_date': issue_date,
                    'expiry_date': expiry_date,
                    'status': status,
                    'revenue': (i + 1) * 1000000  # 1M à 20M XAF
                }
            )
            
            if created:
                titles.append(title)
        
        self.stdout.write(f'   ✅ Créés: {len(titles)} titres existants')
        return titles

    def create_title_requests(self, operators, service_types, users, count=15):
        """Crée des demandes de titres"""
        requests = []
        statuses = ['en_attente', 'en_cours', 'validee', 'refusee']
        priorities = ['basse', 'normale', 'haute', 'urgente']
        
        for i in range(count):
            operator = operators[i % len(operators)]
            service_type = service_types[i % len(service_types)]
            requester = users[i % len(users)]
            status = statuses[i % len(statuses)]
            priority = priorities[i % len(priorities)]
            
            request, created = TitleRequest.objects.get_or_create(
                title=f"Demande de titre {i+1} - {service_type.name}",
                defaults={
                    'description': f"Demande détaillée pour un titre de {service_type.name.lower()} "
                                 f"dans la région {i % 10 + 1}. Cette demande concerne "
                                 f"l'opérateur {operator.name} et nécessite une analyse approfondie.",
                    'operator': operator,
                    'requester': requester,
                    'service_type': service_type,
                    'region': f"Région {i % 10 + 1}",
                    'frequency_range': f"{900 + i * 25}-{950 + i * 25} MHz",
                    'status': status,
                    'priority': priority,
                    'internal_notes': f"Notes internes pour la demande {i+1}",
                    'submission_date': timezone.now() - timedelta(days=i * 7)
                }
            )
            
            if created:
                requests.append(request)
        
        self.stdout.write(f'   ✅ Créées: {len(requests)} demandes de titres')
        return requests

    def create_documents_and_comments(self, requests, users):
        """Crée des documents et commentaires pour les demandes"""
        document_types = ['cni', 'passeport', 'certificat', 'contrat', 'plan']
        
        for i, request in enumerate(requests):
            # Créer quelques documents
            for j in range(min(3, len(document_types))):
                doc_type = document_types[j]
                RequestDocument.objects.get_or_create(
                    title_request=request,
                    document_type=doc_type,
                    defaults={
                        'description': f"Document {doc_type} pour la demande {request.request_number}",
                        'file_size': (j + 1) * 1024 * 1024,  # 1MB, 2MB, 3MB
                        'original_filename': f"{doc_type}_{request.request_number}.pdf"
                    }
                )
            
            # Créer quelques commentaires
            for j in range(min(2, len(users))):
                author = users[j]
                RequestComment.objects.get_or_create(
                    title_request=request,
                    author=author,
                    content=f"Commentaire {j+1} de {author.get_full_name()} sur la demande {request.request_number}",
                    defaults={
                        'is_internal': author.role in ['admin', 'personnel']
                    }
                )
        
        self.stdout.write('   ✅ Créés: documents et commentaires associés')