from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from .models import (
    User, UserProfile, Offer, Application, 
    MeetingSlot, Validation, Rating, Notification
)

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('email', 'username', 'is_actor', 'is_entrepreneur', 'is_staff', 'date_joined')
    list_filter = ('is_actor', 'is_entrepreneur', 'is_staff', 'is_superuser', 'date_joined')
    search_fields = ('email', 'username')
    ordering = ('email',)
    
    fieldsets = BaseUserAdmin.fieldsets + (
        (_('Rôles E-Connect'), {'fields': ('is_actor', 'is_entrepreneur', 'phone')}),
    )

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'organisation', 'secteur', 'localisation', 'score_fiabilite')
    list_filter = ('secteur',)
    search_fields = ('user__email', 'organisation', 'secteur')

@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display = ('titre', 'actor', 'type_offre', 'value_cfa', 'statut', 'applications_count', 'date_publication')
    list_filter = ('type_offre', 'statut', 'date_publication')
    search_fields = ('titre', 'description', 'actor__email')
    readonly_fields = ('views_count', 'date_publication', 'date_modification', 'applications_count')

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('offer', 'entrepreneur', 'statut', 'date_soumission')
    list_filter = ('statut', 'date_soumission')
    search_fields = ('offer__titre', 'entrepreneur__email')

@admin.register(MeetingSlot)
class MeetingSlotAdmin(admin.ModelAdmin):
    list_display = ('application', 'date', 'heure', 'lieu', 'statut')
    list_filter = ('statut', 'date')
    search_fields = ('application__offer__titre', 'lieu')

@admin.register(Validation)
class ValidationAdmin(admin.ModelAdmin):
    list_display = ('application', 'valeur_finale', 'validated_by', 'date_validation')
    list_filter = ('date_validation',)
    search_fields = ('application__offer__titre',)

@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ('auteur', 'cible', 'score', 'date')
    list_filter = ('score', 'date')
    search_fields = ('auteur__email', 'cible__email')

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'type_notification', 'titre', 'is_read', 'created_at')
    list_filter = ('type_notification', 'is_read', 'created_at')
    search_fields = ('user__email', 'titre', 'message')
