from django.core.mail import send_mail
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from .models import Notification

def send_notification(subject, message, recipient_list):
    """Envoie une notification par email"""
    try:
        send_mail(
            subject=f"[E-Connect] {subject}",
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else 'noreply@e-connect.com',
            recipient_list=recipient_list,
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Erreur lors de l'envoi de l'email: {e}")
        return False

def create_notification(user, type_notification, titre, message):
    """Crée une notification dans la base de données"""
    return Notification.objects.create(
        user=user,
        type_notification=type_notification,
        titre=titre,
        message=message
    )

def format_currency(amount):
    """Formate un montant en FCFA"""
    return f"{amount:,.0f} FCFA".replace(',', ' ')

def get_user_role_display(user):
    """Retourne le rôle de l'utilisateur en français"""
    if user.is_superuser:
        return _("Administrateur")
    elif user.is_actor:
        return _("Acteur")
    elif user.is_entrepreneur:
        return _("Entrepreneur")
    else:
        return _("Utilisateur")
