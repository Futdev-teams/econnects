from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Avg

class User(AbstractUser):
    email = models.EmailField(unique=True, verbose_name=_("Email"))
    is_actor = models.BooleanField(default=False, verbose_name=_("Est acteur"))
    is_entrepreneur = models.BooleanField(default=False, verbose_name=_("Est entrepreneur"))
    phone = models.CharField(max_length=20, blank=True, verbose_name=_("Téléphone"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    class Meta:
        verbose_name = _("Utilisateur")
        verbose_name_plural = _("Utilisateurs")
    
    def __str__(self):
        return self.email
    
    @property
    def average_rating(self):
        ratings = self.ratings_received.all()
        if ratings:
            return ratings.aggregate(Avg('score'))['score__avg']
        return 5.0

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    organisation = models.CharField(max_length=255, verbose_name=_("Organisation"))
    secteur = models.CharField(max_length=255, blank=True, verbose_name=_("Secteur"))
    localisation = models.CharField(max_length=255, blank=True, verbose_name=_("Localisation"))
    bio = models.TextField(blank=True, verbose_name=_("Biographie"))
    photo = models.ImageField(upload_to='profiles/', blank=True, null=True, verbose_name=_("Photo"))
    website = models.URLField(blank=True, verbose_name=_("Site web"))
    linkedin = models.URLField(blank=True, verbose_name=_("LinkedIn"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _("Profil utilisateur")
        verbose_name_plural = _("Profils utilisateurs")
    
    def __str__(self):
        return f"Profil de {self.user.email}"
    
    @property
    def score_fiabilite(self):
        return self.user.average_rating

class Offer(models.Model):
    TYPE_CHOICES = [
        ('cash', _('Cash')),
        ('service', _('Service')),
        ('material', _('Matériel')),
        ('equity', _('Equity')),
        ('revshare', _('Revenue Share')),
    ]
    
    STATUS_CHOICES = [
        ('draft', _('Brouillon')),
        ('published', _('Publiée')),
        ('finalized', _('Finalisée')),
        ('archived', _('Archivée')),
    ]
    
    actor = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'is_actor': True}, related_name='offers')
    titre = models.CharField(max_length=255, verbose_name=_("Titre"))
    description = models.TextField(verbose_name=_("Description"))
    type_offre = models.CharField(max_length=50, choices=TYPE_CHOICES, verbose_name=_("Type d'offre"))
    value_cfa = models.PositiveIntegerField(verbose_name=_("Valeur en FCFA"))
    contreparties = models.TextField(blank=True, verbose_name=_("Contreparties"))
    conditions = models.TextField(blank=True, verbose_name=_("Conditions"))
    lieux_possibles = models.CharField(max_length=255, blank=True, verbose_name=_("Lieux possibles"))
    date_disponibilite = models.DateField(verbose_name=_("Date de disponibilité"))
    date_expiration = models.DateField(null=True, blank=True, verbose_name=_("Date d'expiration"))
    statut = models.CharField(max_length=50, choices=STATUS_CHOICES, default='draft', verbose_name=_("Statut"))
    date_publication = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    views_count = models.PositiveIntegerField(default=0)
    
    class Meta:
        verbose_name = _("Offre")
        verbose_name_plural = _("Offres")
        ordering = ['-date_publication']
    
    def __str__(self):
        return self.titre
    
    @property
    def can_be_modified(self):
        return not self.applications.exists()
    
    @property
    def applications_count(self):
        return self.applications.count()

class Application(models.Model):
    STATUS_CHOICES = [
        ('submitted', _('Soumise')),
        ('under_review', _('En cours d\'examen')),
        ('accepted', _('Acceptée')),
        ('rejected', _('Refusée')),
    ]
    
    offer = models.ForeignKey(Offer, on_delete=models.CASCADE, related_name='applications')
    entrepreneur = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'is_entrepreneur': True}, related_name='applications')
    pitch = models.TextField(verbose_name=_("Pitch"))
    fichier_joint = models.FileField(upload_to='applications/', blank=True, null=True, verbose_name=_("Fichier joint"))
    statut = models.CharField(max_length=50, choices=STATUS_CHOICES, default='submitted', verbose_name=_("Statut"))
    commentaire_acteur = models.TextField(blank=True, verbose_name=_("Commentaire de l'acteur"))
    date_soumission = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _("Candidature")
        verbose_name_plural = _("Candidatures")
        unique_together = ['offer', 'entrepreneur']
        ordering = ['-date_soumission']
    
    def __str__(self):
        return f"Candidature de {self.entrepreneur.email} à {self.offer.titre}"

class MeetingSlot(models.Model):
    STATUS_CHOICES = [
        ('proposed', _('Proposé')),
        ('confirmed', _('Confirmé')),
        ('completed', _('Terminé')),
        ('cancelled', _('Annulé')),
        ('expired', _('Expiré')),
    ]
    
    application = models.OneToOneField(Application, on_delete=models.CASCADE, related_name='meeting')
    date = models.DateField(verbose_name=_("Date"))
    heure = models.TimeField(verbose_name=_("Heure"))
    lieu = models.CharField(max_length=255, verbose_name=_("Lieu"))
    description = models.TextField(blank=True, verbose_name=_("Description"))
    qr_code = models.ImageField(upload_to='qrcodes/', blank=True, null=True)
    statut = models.CharField(max_length=50, choices=STATUS_CHOICES, default='proposed', verbose_name=_("Statut"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _("Rendez-vous")
        verbose_name_plural = _("Rendez-vous")
    
    def __str__(self):
        return f"RDV pour {self.application}"

class Validation(models.Model):
    application = models.OneToOneField(Application, on_delete=models.CASCADE, related_name='validation')
    valeur_finale = models.PositiveIntegerField(verbose_name=_("Valeur finale"))
    commentaires = models.TextField(blank=True, verbose_name=_("Commentaires"))
    documents = models.FileField(upload_to='validations/', blank=True, null=True, verbose_name=_("Documents"))
    date_validation = models.DateTimeField(auto_now_add=True)
    validated_by = models.ForeignKey(User, on_delete=models.CASCADE)
    
    class Meta:
        verbose_name = _("Validation")
        verbose_name_plural = _("Validations")
    
    def __str__(self):
        return f"Validation de {self.application}"

class Rating(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='ratings')
    auteur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ratings_given')
    cible = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ratings_received')
    score = models.IntegerField(choices=[(i, str(i)) for i in range(1, 6)], verbose_name=_("Score"))
    commentaire = models.TextField(blank=True, verbose_name=_("Commentaire"))
    date = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _("Évaluation")
        verbose_name_plural = _("Évaluations")
        unique_together = ['application', 'auteur']
    
    def __str__(self):
        return f"{self.auteur.email} note {self.cible.email} ({self.score})"

class Notification(models.Model):
    TYPE_CHOICES = [
        ('application', _('Candidature')),
        ('meeting', _('Rendez-vous')),
        ('validation', _('Validation')),
        ('rating', _('Évaluation')),
        ('system', _('Système')),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    type_notification = models.CharField(max_length=50, choices=TYPE_CHOICES)
    titre = models.CharField(max_length=255)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _("Notification")
        verbose_name_plural = _("Notifications")
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Notification pour {self.user.email}: {self.titre}"
