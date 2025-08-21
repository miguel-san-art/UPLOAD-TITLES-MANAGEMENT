from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from django.contrib.auth.models import AbstractUser
from django.core.validators import FileExtensionValidator


class User(AbstractUser):
    """Modèle utilisateur personnalisé avec rôles"""
    ROLE_CHOICES = [
        ('admin', 'Administrateur'),
        ('personnel', 'Personnel d\'entreprise'),
        ('operateur', 'Opérateur'),
        ('utilisateur', 'Utilisateur'),
    ]
    
    role = models.CharField(
        max_length=20, 
        choices=ROLE_CHOICES, 
        default='utilisateur',
        verbose_name="Rôle"
    )
    phone = models.CharField(max_length=20, blank=True, verbose_name="Téléphone")
    department = models.CharField(max_length=100, blank=True, verbose_name="Département")
    is_active = models.BooleanField(default=True, verbose_name="Actif")
    
    class Meta:
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"
        ordering = ['username']
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    @property
    def is_admin(self):
        return self.role == 'admin'
    
    @property
    def is_personnel(self):
        return self.role == 'personnel'
    
    @property
    def is_operateur(self):
        return self.role == 'operateur'


class ServiceType(models.Model):
    """Modèle pour les types de service"""
    name = models.CharField(max_length=100, unique=True, verbose_name="Nom du type de service")
    description = models.TextField(blank=True, verbose_name="Description")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Date de mise à jour")

    class Meta:
        verbose_name = "Type de service"
        verbose_name_plural = "Types de service"
        ordering = ['name']

    def __str__(self):
        return self.name


class Operator(models.Model):
    """Modèle pour les opérateurs"""
    name = models.CharField(max_length=200, unique=True, verbose_name="Nom de l'opérateur")
    region = models.CharField(max_length=100, blank=True, verbose_name="Région")
    contact_email = models.EmailField(blank=True, verbose_name="Email de contact")
    contact_phone = models.CharField(max_length=20, blank=True, verbose_name="Téléphone de contact")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Date de mise à jour")

    class Meta:
        verbose_name = "Opérateur"
        verbose_name_plural = "Opérateurs"
        ordering = ['name']

    def __str__(self):
        return self.name


class TelecomTitle(models.Model):
    """Modèle pour les titres de télécommunications"""
    STATUS_CHOICES = [
        ('actif', 'Actif'),
        ('expiré', 'Expiré'),
        ('suspendu', 'Suspendu'),
        ('révoqué', 'Révoqué'),
    ]

    operator = models.ForeignKey(
        Operator, 
        on_delete=models.CASCADE, 
        verbose_name="Opérateur",
        related_name='titles'
    )
    service_type = models.ForeignKey(
        ServiceType, 
        on_delete=models.CASCADE, 
        verbose_name="Type de service",
        related_name='titles'
    )
    title_number = models.CharField(
        max_length=100, 
        unique=True, 
        verbose_name="Numéro de titre"
    )
    frequency_range = models.CharField(
        max_length=200, 
        blank=True, 
        verbose_name="Plage de fréquence"
    )
    region = models.CharField(
        max_length=100, 
        blank=True, 
        verbose_name="Région"
    )
    issue_date = models.DateField(
        verbose_name="Date d'émission"
    )
    expiry_date = models.DateField(
        verbose_name="Date d'expiration"
    )
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='actif',
        verbose_name="Statut"
    )
    revenue = models.DecimalField(
        max_digits=15, 
        decimal_places=2, 
        default=0,
        validators=[MinValueValidator(0)],
        verbose_name="Revenus (XAF)"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Date de mise à jour")

    class Meta:
        verbose_name = "Titre de télécommunication"
        verbose_name_plural = "Titres de télécommunications"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['operator', 'service_type']),
            models.Index(fields=['status', 'expiry_date']),
            models.Index(fields=['title_number']),
        ]

    def __str__(self):
        return f"{self.title_number} - {self.operator.name}"

    @property
    def is_expired(self):
        """Vérifie si le titre est expiré"""
        return self.expiry_date < timezone.now().date()

    @property
    def is_expiring_soon(self):
        """Vérifie si le titre expire dans les 30 prochains jours"""
        from datetime import timedelta
        return (self.expiry_date - timezone.now().date()) <= timedelta(days=30)

    def save(self, *args, **kwargs):
        # Mettre à jour automatiquement le statut si expiré
        if self.is_expired and self.status == 'actif':
            self.status = 'expiré'
        super().save(*args, **kwargs)


class TitleRequest(models.Model):
    """Modèle pour les demandes de titres"""
    STATUS_CHOICES = [
        ('en_attente', 'En attente'),
        ('en_cours', 'En cours de traitement'),
        ('validee', 'Validée'),
        ('refusee', 'Refusée'),
        ('annulee', 'Annulée'),
    ]
    
    PRIORITY_CHOICES = [
        ('basse', 'Basse'),
        ('normale', 'Normale'),
        ('haute', 'Haute'),
        ('urgente', 'Urgente'),
    ]
    
    # Informations de base
    request_number = models.CharField(
        max_length=50, 
        unique=True, 
        verbose_name="Numéro de demande"
    )
    title = models.CharField(
        max_length=200, 
        verbose_name="Titre de la demande"
    )
    description = models.TextField(verbose_name="Description détaillée")
    
    # Opérateur et demandeur
    operator = models.ForeignKey(
        Operator, 
        on_delete=models.CASCADE, 
        verbose_name="Opérateur",
        related_name='title_requests'
    )
    requester = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        verbose_name="Demandeur",
        related_name='submitted_requests'
    )
    
    # Détails de la demande
    service_type = models.ForeignKey(
        ServiceType, 
        on_delete=models.CASCADE, 
        verbose_name="Type de service",
        related_name='title_requests'
    )
    region = models.CharField(max_length=100, verbose_name="Région concernée")
    frequency_range = models.CharField(
        max_length=200, 
        blank=True, 
        verbose_name="Plage de fréquence demandée"
    )
    
    # Statut et priorité
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='en_attente',
        verbose_name="Statut"
    )
    priority = models.CharField(
        max_length=20, 
        choices=PRIORITY_CHOICES, 
        default='normale',
        verbose_name="Priorité"
    )
    
    # Dates
    submission_date = models.DateTimeField(
        auto_now_add=True, 
        verbose_name="Date de soumission"
    )
    processing_date = models.DateTimeField(
        null=True, 
        blank=True, 
        verbose_name="Date de traitement"
    )
    validation_date = models.DateTimeField(
        null=True, 
        blank=True, 
        verbose_name="Date de validation"
    )
    
    # Commentaires et notes
    internal_notes = models.TextField(
        blank=True, 
        verbose_name="Notes internes"
    )
    rejection_reason = models.TextField(
        blank=True, 
        verbose_name="Raison du refus"
    )
    
    # Validation
    validated_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        verbose_name="Validé par",
        related_name='validated_requests'
    )
    
    # Lien avec le titre final (si validé)
    final_title = models.OneToOneField(
        TelecomTitle,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Titre final",
        related_name='source_request'
    )
    
    class Meta:
        verbose_name = "Demande de titre"
        verbose_name_plural = "Demandes de titres"
        ordering = ['-submission_date']
        indexes = [
            models.Index(fields=['status', 'priority']),
            models.Index(fields=['operator', 'service_type']),
            models.Index(fields=['submission_date']),
        ]
    
    def __str__(self):
        return f"Demande {self.request_number} - {self.title}"
    
    def save(self, *args, **kwargs):
        # Générer automatiquement le numéro de demande
        if not self.request_number:
            self.request_number = self._generate_request_number()
        
        # Mettre à jour les dates selon le statut
        if self.status == 'en_cours' and not self.processing_date:
            self.processing_date = timezone.now()
        elif self.status == 'validee' and not self.validation_date:
            self.validation_date = timezone.now()
        
        super().save(*args, **kwargs)
    
    def _generate_request_number(self):
        """Génère un numéro de demande unique"""
        from datetime import datetime
        year = datetime.now().year
        count = TitleRequest.objects.filter(
            submission_date__year=year
        ).count() + 1
        return f"DEM-{year}-{count:04d}"
    
    @property
    def is_pending(self):
        return self.status == 'en_attente'
    
    @property
    def is_processing(self):
        return self.status == 'en_cours'
    
    @property
    def is_approved(self):
        return self.status == 'validee'
    
    @property
    def is_rejected(self):
        return self.status == 'refusee'
    
    @property
    def processing_time(self):
        """Calcule le temps de traitement en jours"""
        if self.processing_date and self.submission_date:
            return (self.processing_date - self.submission_date).days
        return None


class RequestDocument(models.Model):
    """Modèle pour les documents joints aux demandes"""
    DOCUMENT_TYPES = [
        ('cni', 'Carte Nationale d\'Identité'),
        ('passeport', 'Passeport'),
        ('certificat', 'Certificat'),
        ('contrat', 'Contrat'),
        ('plan', 'Plan technique'),
        ('autre', 'Autre'),
    ]
    
    title_request = models.ForeignKey(
        TitleRequest,
        on_delete=models.CASCADE,
        verbose_name="Demande associée",
        related_name='documents'
    )
    document_type = models.CharField(
        max_length=20,
        choices=DOCUMENT_TYPES,
        verbose_name="Type de document"
    )
    file = models.FileField(
        upload_to='request_documents/%Y/%m/%d/',
        verbose_name="Fichier",
        validators=[FileExtensionValidator(
            allowed_extensions=['pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png']
        )]
    )
    original_filename = models.CharField(
        max_length=255,
        verbose_name="Nom original du fichier"
    )
    file_size = models.PositiveIntegerField(
        verbose_name="Taille du fichier (octets)"
    )
    uploaded_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date d'upload"
    )
    description = models.TextField(
        blank=True,
        verbose_name="Description du document"
    )
    
    class Meta:
        verbose_name = "Document de demande"
        verbose_name_plural = "Documents de demande"
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"{self.get_document_type_display()} - {self.original_filename}"
    
    def save(self, *args, **kwargs):
        if self.file and not self.file_size:
            self.file_size = self.file.size
        if self.file and not self.original_filename:
            self.original_filename = self.file.name.split('/')[-1]
        super().save(*args, **kwargs)


class RequestComment(models.Model):
    """Modèle pour les commentaires sur les demandes"""
    title_request = models.ForeignKey(
        TitleRequest,
        on_delete=models.CASCADE,
        verbose_name="Demande associée",
        related_name='comments'
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name="Auteur",
        related_name='request_comments'
    )
    content = models.TextField(verbose_name="Contenu du commentaire")
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date de création"
    )
    is_internal = models.BooleanField(
        default=False,
        verbose_name="Commentaire interne"
    )
    
    class Meta:
        verbose_name = "Commentaire de demande"
        verbose_name_plural = "Commentaires de demande"
        ordering = ['created_at']
    
    def __str__(self):
        return f"Commentaire par {self.author.username} sur {self.title_request}"


class ExcelUpload(models.Model):
    """Modèle pour tracer les uploads Excel"""
    file = models.FileField(upload_to='excel_uploads/', verbose_name="Fichier Excel")
    uploaded_at = models.DateTimeField(auto_now_add=True, verbose_name="Date d'upload")
    processed = models.BooleanField(default=False, verbose_name="Traité")
    records_processed = models.IntegerField(default=0, verbose_name="Enregistrements traités")
    error_message = models.TextField(blank=True, verbose_name="Message d'erreur")

    class Meta:
        verbose_name = "Upload Excel"
        verbose_name_plural = "Uploads Excel"
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"Upload {self.id} - {self.file.name}" 