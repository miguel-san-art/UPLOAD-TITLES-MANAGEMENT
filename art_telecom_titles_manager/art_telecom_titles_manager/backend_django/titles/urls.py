from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Configuration du routeur DRF
router = DefaultRouter()
router.register(r'service-types', views.ServiceTypeViewSet)
router.register(r'operators', views.OperatorViewSet)
router.register(r'titles', views.TelecomTitleViewSet)
router.register(r'excel-uploads', views.ExcelUploadViewSet)
router.register(r'users', views.UserViewSet)
router.register(r'title-requests', views.TitleRequestViewSet)
router.register(r'request-documents', views.RequestDocumentViewSet)
router.register(r'request-comments', views.RequestCommentViewSet)
router.register(r'statistics', views.StatisticsViewSet, basename='statistics')
router.register(r'auth', views.AuthViewSet, basename='auth')

# URLs de l'API
urlpatterns = [
    # URLs du routeur (sans préfixe api/ car déjà dans /api/)
    path('', include(router.urls)),
    
    # URLs spécifiques pour l'authentification
    path('auth/login/', views.AuthViewSet.as_view({'post': 'login'}), name='auth_login'),
    path('auth/refresh/', views.AuthViewSet.as_view({'post': 'refresh'}), name='auth_refresh'),
    path('auth/logout/', views.AuthViewSet.as_view({'post': 'logout'}), name='auth_logout'),
    
    # URLs pour les actions spécifiques des demandes
    path('title-requests/<int:pk>/validate/', 
         views.TitleRequestViewSet.as_view({'post': 'validate_request'}), 
         name='validate_request'),
    path('title-requests/<int:pk>/reject/', 
         views.TitleRequestViewSet.as_view({'post': 'reject_request'}), 
         name='reject_request'),
    path('title-requests/<int:pk>/add-comment/', 
         views.TitleRequestViewSet.as_view({'post': 'add_comment'}), 
         name='add_comment'),
    
    # URLs pour les statistiques
    path('statistics/dashboard/', 
         views.StatisticsViewSet.as_view({'get': 'dashboard'}), 
         name='dashboard_stats'),
    
    # URLs de compatibilité (conservées)
    path('upload-excel/', views.upload_excel, name='upload_excel'),
    path('get-statistics/', views.get_statistics, name='get_statistics'),
] 