from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.views.decorators.http import require_http_methods
from django.db.models import Q, Count, Sum
from django.utils import timezone
from datetime import datetime, timedelta
import json
import os
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.authentication import JWTAuthentication
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import (
    ServiceType, Operator, TelecomTitle, ExcelUpload,
    User, TitleRequest, RequestDocument, RequestComment
)
from .serializers import (
    ServiceTypeSerializer, OperatorSerializer, TelecomTitleSerializer,
    ExcelUploadSerializer, UserSerializer, UserCreateSerializer,
    TitleRequestSerializer, TitleRequestCreateSerializer, TitleRequestUpdateSerializer,
    RequestDocumentSerializer, RequestCommentSerializer
)


# Vues d'authentification JWT
class AuthViewSet(viewsets.ViewSet):
    """Vues pour l'authentification JWT"""
    permission_classes = [permissions.AllowAny]
    
    @action(detail=False, methods=['post'])
    def login(self, request):
        """Connexion utilisateur avec JWT"""
        username = request.data.get('username')
        password = request.data.get('password')
        
        if not username or not password:
            return Response({
                'error': 'Nom d\'utilisateur et mot de passe requis'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        user = authenticate(username=username, password=password)
        if not user:
            return Response({
                'error': 'Identifiants invalides'
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        if not user.is_active:
            return Response({
                'error': 'Compte désactivé'
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        # Générer les tokens JWT
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'access_token': str(refresh.access_token),
            'refresh_token': str(refresh),
            'user': UserSerializer(user).data
        })
    
    @action(detail=False, methods=['post'])
    def refresh(self, request):
        """Rafraîchir le token JWT"""
        refresh_token = request.data.get('refresh_token')
        if not refresh_token:
            return Response({
                'error': 'Token de rafraîchissement requis'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            refresh = RefreshToken(refresh_token)
            return Response({
                'access_token': str(refresh.access_token)
            })
        except Exception as e:
            return Response({
                'error': 'Token invalide'
            }, status=status.HTTP_401_UNAUTHORIZED)
    
    @action(detail=False, methods=['post'])
    def logout(self, request):
        """Déconnexion utilisateur"""
        # Avec JWT, on ne peut pas invalider côté serveur
        # Le client doit supprimer le token
        return Response({'message': 'Déconnexion réussie'})


class UserViewSet(viewsets.ModelViewSet):
    """Vues pour la gestion des utilisateurs"""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['role', 'is_active', 'department']
    search_fields = ['username', 'first_name', 'last_name', 'email']
    ordering_fields = ['username', 'date_joined', 'role']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer
        return UserSerializer
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        return [IsAuthenticated()]
    
    @action(detail=False, methods=['get'])
    def profile(self, request):
        """Récupérer le profil de l'utilisateur connecté"""
        return Response(UserSerializer(request.user).data)
    
    @action(detail=False, methods=['put', 'patch'])
    def update_profile(self, request):
        """Mettre à jour le profil de l'utilisateur connecté"""
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class TitleRequestViewSet(viewsets.ModelViewSet):
    """Vues pour la gestion des demandes de titres"""
    queryset = TitleRequest.objects.all()
    serializer_class = TitleRequestSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'priority', 'operator', 'service_type', 'region']
    search_fields = ['title', 'description', 'request_number']
    ordering_fields = ['submission_date', 'priority', 'status']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return TitleRequestCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return TitleRequestUpdateSerializer
        return TitleRequestSerializer
    
    def get_queryset(self):
        """Filtrer les demandes selon le rôle de l'utilisateur"""
        user = self.request.user
        
        if user.is_admin:
            return TitleRequest.objects.all()
        elif user.is_personnel:
            return TitleRequest.objects.all()
        elif user.is_operateur:
            return TitleRequest.objects.filter(requester=user)
        else:
            return TitleRequest.objects.filter(requester=user)
    
    @action(detail=True, methods=['post'])
    def validate_request(self, request, pk=None):
        """Valider une demande de titre"""
        title_request = self.get_object()
        user = request.user
        
        if not (user.is_personnel or user.is_admin):
            return Response({
                'error': 'Vous n\'avez pas les permissions pour valider cette demande'
            }, status=status.HTTP_403_FORBIDDEN)
        
        if title_request.status != 'en_cours':
            return Response({
                'error': 'Seules les demandes en cours peuvent être validées'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Changer le statut à validé
        title_request.status = 'validee'
        title_request.validated_by = user
        title_request.validation_date = timezone.now()
        title_request.save()
        
        # Créer automatiquement le titre final
        final_title = TelecomTitle.objects.create(
            operator=title_request.operator,
            service_type=title_request.service_type,
            title_number=f"TIT-{datetime.now().year}-{TelecomTitle.objects.filter(
                issue_date__year=datetime.now().year
            ).count() + 1:04d}",
            frequency_range=title_request.frequency_range or '',
            region=title_request.region,
            issue_date=timezone.now().date(),
            expiry_date=(timezone.now() + timedelta(days=365)).date(),
            status='actif',
            revenue=0
        )
        
        # Lier le titre final à la demande
        title_request.final_title = final_title
        title_request.save()
        
        return Response({
            'message': 'Demande validée avec succès',
            'title_request': TitleRequestSerializer(title_request).data,
            'final_title': TelecomTitleSerializer(final_title).data
        })
    
    @action(detail=True, methods=['post'])
    def reject_request(self, request, pk=None):
        """Refuser une demande de titre"""
        title_request = self.get_object()
        user = request.user
        rejection_reason = request.data.get('rejection_reason', '')
        
        if not (user.is_personnel or user.is_admin):
            return Response({
                'error': 'Vous n\'avez pas les permissions pour refuser cette demande'
            }, status=status.HTTP_403_FORBIDDEN)
        
        if title_request.status not in ['en_attente', 'en_cours']:
            return Response({
                'error': 'Cette demande ne peut plus être refusée'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        title_request.status = 'refusee'
        title_request.rejection_reason = rejection_reason
        title_request.save()
        
        return Response({
            'message': 'Demande refusée',
            'title_request': TitleRequestSerializer(title_request).data
        })
    
    @action(detail=True, methods=['post'])
    def add_comment(self, request, pk=None):
        """Ajouter un commentaire à une demande"""
        title_request = self.get_object()
        user = request.user
        
        content = request.data.get('content', '')
        is_internal = request.data.get('is_internal', False)
        
        if not content:
            return Response({
                'error': 'Le contenu du commentaire est requis'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        comment = RequestComment.objects.create(
            title_request=title_request,
            author=user,
            content=content,
            is_internal=is_internal
        )
        
        return Response({
            'message': 'Commentaire ajouté',
            'comment': RequestCommentSerializer(comment).data
        })
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Statistiques des demandes"""
        user = request.user
        
        if not (user.is_personnel or user.is_admin):
            return Response({
                'error': 'Accès non autorisé'
            }, status=status.HTTP_403_FORBIDDEN)
        
        queryset = self.get_queryset()
        
        stats = {
            'total': queryset.count(),
            'en_attente': queryset.filter(status='en_attente').count(),
            'en_cours': queryset.filter(status='en_cours').count(),
            'validees': queryset.filter(status='validee').count(),
            'refusees': queryset.filter(status='refusee').count(),
            'par_priorite': {
                'basse': queryset.filter(priority='basse').count(),
                'normale': queryset.filter(priority='normale').count(),
                'haute': queryset.filter(priority='haute').count(),
                'urgente': queryset.filter(priority='urgente').count(),
            },
            'par_operateur': list(queryset.values('operator__name').annotate(
                count=Count('id')
            ).order_by('-count')[:10]),
            'traitement_moyen': queryset.filter(
                processing_date__isnull=False
            ).aggregate(
                avg_days=Sum('processing_time') / Count('id')
            )['avg_days'] or 0
        }
        
        return Response(stats)


class RequestDocumentViewSet(viewsets.ModelViewSet):
    """Vues pour la gestion des documents de demande"""
    queryset = RequestDocument.objects.all()
    serializer_class = RequestDocumentSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    
    def get_queryset(self):
        """Filtrer les documents selon les permissions"""
        user = self.request.user
        
        if user.is_admin or user.is_personnel:
            return RequestDocument.objects.all()
        else:
            return RequestDocument.objects.filter(
                title_request__requester=user
            )
    
    def perform_create(self, serializer):
        """Créer un document avec l'utilisateur connecté"""
        serializer.save()


class RequestCommentViewSet(viewsets.ModelViewSet):
    """Vues pour la gestion des commentaires de demande"""
    queryset = RequestComment.objects.all()
    serializer_class = RequestCommentSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    
    def get_queryset(self):
        """Filtrer les commentaires selon les permissions"""
        user = self.request.user
        
        if user.is_admin or user.is_personnel:
            return RequestComment.objects.all()
        else:
            return RequestComment.objects.filter(
                title_request__requester=user
            )
    
    def perform_create(self, serializer):
        """Créer un commentaire avec l'utilisateur connecté"""
        serializer.save()


# Vues existantes conservées
class ServiceTypeViewSet(viewsets.ModelViewSet):
    queryset = ServiceType.objects.all()
    serializer_class = ServiceTypeSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]


class OperatorViewSet(viewsets.ModelViewSet):
    queryset = Operator.objects.all()
    serializer_class = OperatorSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['region']
    search_fields = ['name', 'contact_email']
    ordering_fields = ['name', 'region']


class TelecomTitleViewSet(viewsets.ModelViewSet):
    queryset = TelecomTitle.objects.all()
    serializer_class = TelecomTitleSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'operator', 'service_type', 'region']
    search_fields = ['title_number', 'operator__name']
    ordering_fields = ['issue_date', 'expiry_date', 'status', 'revenue']


class ExcelUploadViewSet(viewsets.ModelViewSet):
    queryset = ExcelUpload.objects.all()
    serializer_class = ExcelUploadSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    
    @action(detail=True, methods=['post'])
    def process(self, request, pk=None):
        """Traiter un fichier Excel uploadé"""
        excel_upload = self.get_object()
        
        if excel_upload.processed:
            return Response({
                'error': 'Ce fichier a déjà été traité'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # Pour l'instant, on simule le traitement
            # En production, vous pourriez utiliser openpyxl ou xlrd
            records_processed = 1  # Simulation
            
            excel_upload.processed = True
            excel_upload.records_processed = records_processed
            excel_upload.save()
            
            return Response({
                'message': f'Fichier traité avec succès. {records_processed} enregistrements traités.',
                'records_processed': records_processed
            })
            
        except Exception as e:
            excel_upload.error_message = str(e)
            excel_upload.save()
            
            return Response({
                'error': f'Erreur lors du traitement: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# Vues pour les statistiques
class StatisticsViewSet(viewsets.ViewSet):
    """Vues pour les statistiques et analyses"""
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    
    @action(detail=False, methods=['get'])
    def dashboard(self, request):
        """Statistiques du tableau de bord"""
        user = request.user
        
        # Statistiques des titres
        titles_stats = {
            'total': TelecomTitle.objects.count(),
            'actifs': TelecomTitle.objects.filter(status='actif').count(),
            'expires': TelecomTitle.objects.filter(status='expiré').count(),
            'suspendus': TelecomTitle.objects.filter(status='suspendu').count(),
            'revogues': TelecomTitle.objects.filter(status='révoqué').count(),
        }
        
        # Statistiques des demandes
        if user.is_admin or user.is_personnel:
            requests_stats = {
                'total': TitleRequest.objects.count(),
                'en_attente': TitleRequest.objects.filter(status='en_attente').count(),
                'en_cours': TitleRequest.objects.filter(status='en_cours').count(),
                'validees': TitleRequest.objects.filter(status='validee').count(),
                'refusees': TitleRequest.objects.filter(status='refusee').count(),
            }
        else:
            requests_stats = {
                'total': TitleRequest.objects.filter(requester=user).count(),
                'en_attente': TitleRequest.objects.filter(requester=user, status='en_attente').count(),
                'en_cours': TitleRequest.objects.filter(requester=user, status='en_cours').count(),
                'validees': TitleRequest.objects.filter(requester=user, status='validee').count(),
                'refusees': TitleRequest.objects.filter(requester=user, status='refusee').count(),
            }
        
        # Revenus totaux
        total_revenue = TelecomTitle.objects.aggregate(
            total=Sum('revenue')
        )['total'] or 0
        
        # Titres expirant bientôt
        expiring_soon = TelecomTitle.objects.filter(
            expiry_date__lte=timezone.now().date() + timedelta(days=30),
            status='actif'
        ).count()
        
        return Response({
            'titles': titles_stats,
            'requests': requests_stats,
            'total_revenue': total_revenue,
            'expiring_soon': expiring_soon
        })


# Vues existantes pour la compatibilité
@csrf_exempt
@require_http_methods(["POST"])
def upload_excel(request):
    """Vue pour l'upload de fichiers Excel (conservée pour compatibilité)"""
    if request.method == 'POST':
        try:
            if 'file' not in request.FILES:
                return JsonResponse({'error': 'Aucun fichier fourni'}, status=400)
            
            excel_file = request.FILES['file']
            
            if not excel_file.name.endswith('.xlsx'):
                return JsonResponse({'error': 'Format de fichier non supporté'}, status=400)
            
            upload = ExcelUpload.objects.create(file=excel_file)
            
            return JsonResponse({
                'message': 'Fichier uploadé avec succès',
                'upload_id': upload.id
            })
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Méthode non autorisée'}, status=405)


@csrf_exempt
@require_http_methods(["GET"])
def get_statistics(request):
    """Vue pour les statistiques (conservée pour compatibilité)"""
    try:
        # Statistiques des titres
        total_titles = TelecomTitle.objects.count()
        active_titles = TelecomTitle.objects.filter(status='actif').count()
        expired_titles = TelecomTitle.objects.filter(status='expiré').count()
        
        # Statistiques des opérateurs
        total_operators = Operator.objects.count()
        
        # Statistiques des types de service
        total_service_types = ServiceType.objects.count()
        
        stats = {
            'titles': {
                'total': total_titles,
                'active': active_titles,
                'expired': expired_titles
            },
            'operators': total_operators,
            'service_types': total_service_types
        }
        
        return JsonResponse(stats)
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500) 