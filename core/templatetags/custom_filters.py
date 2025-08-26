from django import template
from core.models import Application

register = template.Library()

@register.filter(name='filter_by_status')
def filter_by_status(applications, status):
    return applications.filter(statut=status)

import os
from django import template

register = template.Library()

@register.filter(name='basename')
def basename(value):
    """Retourne le nom du fichier sans le chemin complet."""
    return os.path.basename(value or '')