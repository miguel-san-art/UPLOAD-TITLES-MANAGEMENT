from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import (
    ServiceType, Operator, TelecomTitle, ExcelUpload,
    User, TitleRequest, RequestDocument, RequestComment
)


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """Administration des utilisateurs personnalisés"""
    list_display = [
        'username', 'email', 'first_name', 'last_name', 'role',
        'department', 'is_active', 'date_joined'
    ]
    list_filter = ['role', 'is_active', 'department', 'date_joined']
    search_fields = ['username', 'first_name', 'last_name', 'email']
    ordering = ['username']
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Informations personnelles', {
            'fields': ('first_name', 'last_name', 'email', 'phone', 'department')
        }),
        ('Permissions', {
            'fields': ('role', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('Dates importantes', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'password1', 'password2', 'role', 'is_active'),
        }),
    )


@admin.register(TitleRequest)
class TitleRequestAdmin(admin.ModelAdmin):
    """Administration des demandes de titres"""
    list_display = [
        'request_number', 'title', 'operator', 'requester', 'service_type',
        'status', 'priority', 'submission_date', 'region'
    ]
    list_filter = [
        'status', 'priority', 'operator', 'service_type', 'region',
        'submission_date', 'processing_date'
    ]
    search_fields = [
        'request_number', 'title', 'description', 'operator__name',
        'requester__username', 'requester__first_name', 'requester__last_name'
    ]
    ordering = ['-submission_date']
    readonly_fields = ['request_number', 'submission_date', 'processing_date', 'validation_date']
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('request_number', 'title', 'description', 'submission_date')
        }),
        ('Opérateur et demandeur', {
            'fields': ('operator', 'requester', 'service_type')
        }),
        ('Détails techniques', {
            'fields': ('region', 'frequency_range')
        }),
        ('Statut et priorité', {
            'fields': ('status', 'priority', 'internal_notes')
        }),
        ('Traitement', {
            'fields': ('processing_date', 'validation_date', 'validated_by', 'rejection_reason')
        }),
        ('Résultat', {
            'fields': ('final_title',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'operator', 'requester', 'service_type', 'validated_by', 'final_title'
        )
    
    def get_readonly_fields(self, request, obj=None):
        if obj and obj.status in ['validee', 'refusee']:
            return self.readonly_fields + ('status', 'operator', 'service_type')
        return self.readonly_fields


@admin.register(RequestDocument)
class RequestDocumentAdmin(admin.ModelAdmin):
    """Administration des documents de demande"""
    list_display = [
        'id', 'title_request', 'document_type', 'original_filename',
        'file_size_mb', 'uploaded_at'
    ]
    list_filter = ['document_type', 'uploaded_at']
    search_fields = ['original_filename', 'title_request__request_number']
    ordering = ['-uploaded_at']
    readonly_fields = ['file_size', 'uploaded_at']
    
    fieldsets = (
        ('Document', {
            'fields': ('title_request', 'document_type', 'file', 'description')
        }),
        ('Informations techniques', {
            'fields': ('original_filename', 'file_size', 'uploaded_at')
        }),
    )
    
    def file_size_mb(self, obj):
        if obj.file_size:
            return f"{obj.file_size / (1024 * 1024):.2f} MB"
        return "0 MB"
    file_size_mb.short_description = "Taille (MB)"


@admin.register(RequestComment)
class RequestCommentAdmin(admin.ModelAdmin):
    """Administration des commentaires de demande"""
    list_display = [
        'id', 'title_request', 'author', 'content_preview',
        'is_internal', 'created_at'
    ]
    list_filter = ['is_internal', 'created_at', 'author__role']
    search_fields = [
        'content', 'title_request__request_number', 'author__username'
    ]
    ordering = ['-created_at']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Commentaire', {
            'fields': ('title_request', 'author', 'content', 'is_internal')
        }),
        ('Métadonnées', {
            'fields': ('created_at',)
        }),
    )
    
    def content_preview(self, obj):
        return obj.content[:100] + "..." if len(obj.content) > 100 else obj.content
    content_preview.short_description = "Contenu"


@admin.register(ServiceType)
class ServiceTypeAdmin(admin.ModelAdmin):
    """Administration des types de service"""
    list_display = ['name', 'description', 'created_at', 'updated_at']
    search_fields = ['name', 'description']
    ordering = ['name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Operator)
class OperatorAdmin(admin.ModelAdmin):
    """Administration des opérateurs"""
    list_display = ['name', 'region', 'contact_email', 'contact_phone', 'created_at']
    list_filter = ['region', 'created_at']
    search_fields = ['name', 'region', 'contact_email']
    ordering = ['name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(TelecomTitle)
class TelecomTitleAdmin(admin.ModelAdmin):
    """Administration des titres de télécommunications"""
    list_display = [
        'title_number', 'operator', 'service_type', 'status',
        'issue_date', 'expiry_date', 'revenue', 'region'
    ]
    list_filter = [
        'status', 'operator', 'service_type', 'region',
        'issue_date', 'expiry_date'
    ]
    search_fields = [
        'title_number', 'operator__name', 'service_type__name', 'region'
    ]
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('title_number', 'operator', 'service_type')
        }),
        ('Détails techniques', {
            'fields': ('frequency_range', 'region')
        }),
        ('Dates et statut', {
            'fields': ('issue_date', 'expiry_date', 'status')
        }),
        ('Financier', {
            'fields': ('revenue',)
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('operator', 'service_type')


@admin.register(ExcelUpload)
class ExcelUploadAdmin(admin.ModelAdmin):
    """Administration des uploads Excel"""
    list_display = [
        'id', 'file_name', 'uploaded_at', 'processed',
        'records_processed', 'has_errors'
    ]
    list_filter = ['processed', 'uploaded_at']
    search_fields = ['file']
    ordering = ['-uploaded_at']
    readonly_fields = ['uploaded_at', 'processed', 'records_processed', 'error_message']
    
    fieldsets = (
        ('Fichier', {
            'fields': ('file',)
        }),
        ('Traitement', {
            'fields': ('uploaded_at', 'processed', 'records_processed')
        }),
        ('Erreurs', {
            'fields': ('error_message',)
        }),
    )
    
    def file_name(self, obj):
        return obj.file.name.split('/')[-1] if obj.file else "N/A"
    file_name.short_description = "Nom du fichier"
    
    def has_errors(self, obj):
        return bool(obj.error_message)
    has_errors.boolean = True
    has_errors.short_description = "A des erreurs"


# Configuration de l'interface d'administration
admin.site.site_header = "Administration ART Telecom"
admin.site.site_title = "ART Telecom Admin"
admin.site.index_title = "Gestion des titres de télécommunications" 