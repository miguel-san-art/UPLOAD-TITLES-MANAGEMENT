from rest_framework import serializers
from .models import (
    ServiceType, Operator, TelecomTitle, ExcelUpload,
    User, TitleRequest, RequestDocument, RequestComment
)


class UserSerializer(serializers.ModelSerializer):
    """Sérialiseur pour les utilisateurs"""
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    full_name = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'role', 'role_display', 'phone', 'department',
            'is_active', 'date_joined', 'full_name'
        ]
        read_only_fields = ['id', 'date_joined']
    
    def get_full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}".strip() or obj.username


class UserCreateSerializer(serializers.ModelSerializer):
    """Sérialiseur pour la création d'utilisateurs"""
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = [
            'username', 'email', 'first_name', 'last_name',
            'role', 'phone', 'department', 'password', 'password_confirm'
        ]
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Les mots de passe ne correspondent pas")
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class ServiceTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceType
        fields = '__all__'


class OperatorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Operator
        fields = '__all__'


class TelecomTitleSerializer(serializers.ModelSerializer):
    operator_name = serializers.CharField(source='operator.name', read_only=True)
    service_type_name = serializers.CharField(source='service_type.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = TelecomTitle
        fields = '__all__'


class RequestDocumentSerializer(serializers.ModelSerializer):
    """Sérialiseur pour les documents de demande"""
    document_type_display = serializers.CharField(source='get_document_type_display', read_only=True)
    file_url = serializers.SerializerMethodField()
    file_size_mb = serializers.SerializerMethodField()
    
    class Meta:
        model = RequestDocument
        fields = [
            'id', 'title_request', 'document_type', 'document_type_display',
            'file', 'file_url', 'original_filename', 'file_size', 'file_size_mb',
            'uploaded_at', 'description'
        ]
        read_only_fields = ['id', 'file_size', 'uploaded_at']
    
    def get_file_url(self, obj):
        if obj.file:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.file.url)
        return None
    
    def get_file_size_mb(self, obj):
        if obj.file_size:
            return round(obj.file_size / (1024 * 1024), 2)
        return 0


class RequestCommentSerializer(serializers.ModelSerializer):
    """Sérialiseur pour les commentaires de demande"""
    author_name = serializers.CharField(source='author.get_full_name', read_only=True)
    author_username = serializers.CharField(source='author.username', read_only=True)
    
    class Meta:
        model = RequestComment
        fields = [
            'id', 'title_request', 'author', 'author_name', 'author_username',
            'content', 'created_at', 'is_internal'
        ]
        read_only_fields = ['id', 'author', 'created_at']


class TitleRequestSerializer(serializers.ModelSerializer):
    """Sérialiseur pour les demandes de titres"""
    operator_name = serializers.CharField(source='operator.name', read_only=True)
    requester_name = serializers.CharField(source='requester.get_full_name', read_only=True)
    service_type_name = serializers.CharField(source='service_type.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    priority_display = serializers.CharField(source='get_priority_display', read_only=True)
    validated_by_name = serializers.CharField(source='validated_by.get_full_name', read_only=True)
    
    # Relations imbriquées
    documents = RequestDocumentSerializer(many=True, read_only=True)
    comments = RequestCommentSerializer(many=True, read_only=True)
    
    # Champs calculés
    processing_time_days = serializers.SerializerMethodField()
    can_edit = serializers.SerializerMethodField()
    can_validate = serializers.SerializerMethodField()
    
    class Meta:
        model = TitleRequest
        fields = [
            'id', 'request_number', 'title', 'description',
            'operator', 'operator_name', 'requester', 'requester_name',
            'service_type', 'service_type_name', 'region', 'frequency_range',
            'status', 'status_display', 'priority', 'priority_display',
            'submission_date', 'processing_date', 'validation_date',
            'internal_notes', 'rejection_reason', 'validated_by', 'validated_by_name',
            'final_title', 'documents', 'comments',
            'processing_time_days', 'can_edit', 'can_validate'
        ]
        read_only_fields = [
            'id', 'request_number', 'submission_date', 'processing_date', 'validation_date'
        ]
    
    def get_processing_time_days(self, obj):
        return obj.processing_time
    
    def get_can_edit(self, obj):
        """Vérifie si l'utilisateur peut modifier la demande"""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        
        user = request.user
        # L'admin peut tout modifier
        if user.is_admin:
            return True
        # Le personnel peut modifier les demandes en attente ou en cours
        if user.is_personnel and obj.status in ['en_attente', 'en_cours']:
            return True
        # Le demandeur peut modifier sa propre demande si elle est en attente
        if user == obj.requester and obj.status == 'en_attente':
            return True
        return False
    
    def get_can_validate(self, obj):
        """Vérifie si l'utilisateur peut valider la demande"""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        
        user = request.user
        # Seul le personnel et l'admin peuvent valider
        return user.is_personnel or user.is_admin


class TitleRequestCreateSerializer(serializers.ModelSerializer):
    """Sérialiseur pour la création de demandes"""
    documents = RequestDocumentSerializer(many=True, required=False)
    
    class Meta:
        model = TitleRequest
        fields = [
            'title', 'description', 'operator', 'service_type', 'region',
            'frequency_range', 'priority', 'internal_notes', 'documents'
        ]
    
    def create(self, validated_data):
        documents_data = validated_data.pop('documents', [])
        # Définir automatiquement le demandeur
        validated_data['requester'] = self.context['request'].user
        
        # Créer la demande
        title_request = TitleRequest.objects.create(**validated_data)
        
        # Créer les documents associés
        for document_data in documents_data:
            RequestDocument.objects.create(
                title_request=title_request,
                **document_data
            )
        
        return title_request


class TitleRequestUpdateSerializer(serializers.ModelSerializer):
    """Sérialiseur pour la mise à jour de demandes"""
    documents = RequestDocumentSerializer(many=True, required=False)
    
    class Meta:
        model = TitleRequest
        fields = [
            'title', 'description', 'operator', 'service_type', 'region',
            'frequency_range', 'priority', 'internal_notes', 'rejection_reason',
            'status', 'documents'
        ]
    
    def update(self, instance, validated_data):
        documents_data = validated_data.pop('documents', [])
        
        # Mettre à jour la demande
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # Mettre à jour les documents si fournis
        if documents_data:
            # Supprimer les anciens documents
            instance.documents.all().delete()
            # Créer les nouveaux documents
            for document_data in documents_data:
                RequestDocument.objects.create(
                    title_request=instance,
                    **document_data
                )
        
        return instance


class ExcelUploadSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExcelUpload
        fields = '__all__'


class StatisticsSerializer(serializers.Serializer):
    total_titles = serializers.IntegerField()
    active_titles = serializers.IntegerField()
    expiring_soon = serializers.IntegerField()
    total_revenue = serializers.DecimalField(max_digits=15, decimal_places=2)
    titles_by_operator = serializers.ListField()
    titles_by_service_type = serializers.ListField()
    titles_by_region = serializers.ListField() 