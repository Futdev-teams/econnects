from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, TemplateView, DetailView
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth import login
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import HttpResponse, JsonResponse, FileResponse
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.db.models import Q, Sum, Count, Avg
from django.utils import timezone
from datetime import datetime, timedelta
import json
import csv
import qrcode
from io import BytesIO
from django.core.files import File
from django.template.loader import get_template
from django.db.models.functions import TruncMonth

from .models import (
    User, UserProfile, Offer, Application, MeetingSlot, 
    Validation, Rating, Notification
)
from .forms import (
    UserRegisterForm, LoginForm, OfferForm, ApplicationForm, 
    MeetingSlotForm, UserProfileForm, RatingForm, ValidationForm
)
from .utils import send_notification, create_notification

# ------------------------
# PAGE D'ACCUEIL
# ------------------------
class HomeView(TemplateView):
    template_name = 'pages/home.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['offres_disponibles'] = Offer.objects.filter(statut='published').count()
        context['valeur_disponible'] = Offer.objects.filter(statut='published').aggregate(
            Sum('value_cfa'))['value_cfa__sum'] or 0
        context['valeur_distribuee'] = Offer.objects.filter(statut='finalized').aggregate(
            Sum('value_cfa'))['value_cfa__sum'] or 0
        context['total_users'] = User.objects.count()
        context['recent_offers'] = Offer.objects.filter(statut='published').order_by('-date_publication')[:6]
        # Ajout du nombre de notifications non lues si l'utilisateur est connecté
        user = self.request.user
        if user.is_authenticated:
            context['unread_count'] = Notification.objects.filter(user=user, is_read=False).count()
        else:
            context['unread_count'] = 0
        return context

# ------------------------
# AUTHENTIFICATION
# ------------------------
class AuthCombinedView(View):
    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('dashboard')
            
        if request.path_info.endswith('/register/'):
            active_form = 'register'
        elif request.path_info.endswith('/login/'):
            active_form = 'login'
        else:
            active_form = request.GET.get("action", "login")
            
        return render(request, 'pages/auth_combined.html', {
            'login_form': LoginForm(),
            'register_form': UserRegisterForm(),
            'active_form': active_form,
        })
    
    def post(self, request, *args, **kwargs):
        if 'login' in request.POST:
            login_form = LoginForm(data=request.POST)
            register_form = UserRegisterForm()
            if login_form.is_valid():
                user = login_form.get_user()
                login(request, user)
                messages.success(request, _('Connexion réussie !'))
                return redirect('dashboard')
            return render(request, 'pages/auth_combined.html', {
                'login_form': login_form,
                'register_form': register_form,
                'active_form': 'login',
            })
        elif 'register' in request.POST:
            register_form = UserRegisterForm(request.POST)
            login_form = LoginForm()
            if register_form.is_valid():
                user = register_form.save()
                login(request, user)
                messages.success(request, _('Inscription réussie ! Bienvenue sur E-Connect.'))
                return redirect('dashboard')
            return render(request, 'pages/auth_combined.html', {
                'login_form': login_form,
                'register_form': register_form,
                'active_form': 'register',
            })
        return redirect('auth_combined')

class CustomLogoutView(LogoutView):
    next_page = reverse_lazy('home')
    
    def dispatch(self, request, *args, **kwargs):
        messages.success(request, _('Vous avez été déconnecté avec succès.'))
        return super().dispatch(request, *args, **kwargs)

# ------------------------
# DASHBOARD
# ------------------------
class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'pages/dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        if user.is_actor:
            # Statistiques pour les acteurs
            context['offres'] = Offer.objects.filter(actor=user)
            context['offres_count'] = context['offres'].filter(statut='published').count()
            context['applications'] = Application.objects.filter(offer__actor=user)
            context['matches_count'] = context['applications'].filter(statut='accepted').count()
            context['rdvs_count'] = MeetingSlot.objects.filter(
                application__offer__actor=user,
                statut='confirmed'
            ).count()
            context['total_value'] = context['offres'].aggregate(Sum('value_cfa'))['value_cfa__sum'] or 0
            
            # Données pour les graphiques (données réelles)
            context['offers_by_type'] = list(
                context['offres'].values('type_offre').annotate(count=Count('id'))
            )
            context['applications_by_month'] = list(
                context['applications'].annotate(month=TruncMonth('date_soumission'))
                .values('month').annotate(count=Count('id')).order_by('month')
            )
            
        elif user.is_entrepreneur:
            # Statistiques pour les entrepreneurs
            context['applications'] = Application.objects.filter(entrepreneur=user)
            context['offres_count'] = Offer.objects.filter(statut='published').count()
            context['matches_count'] = context['applications'].filter(statut='accepted').count()
            context['rdvs_count'] = MeetingSlot.objects.filter(
                application__entrepreneur=user,
                statut='confirmed'
            ).count()
            
            # Données pour les graphiques
            context['applications_by_status'] = list(
                context['applications'].values('statut').annotate(count=Count('id'))
            )
            
        # Notifications non lues
        context['unread_notifications'] = Notification.objects.filter(
            user=user, is_read=False
        ).count()
        
        return context

# ------------------------
# PROFIL UTILISATEUR
# ------------------------
class ProfileView(LoginRequiredMixin, DetailView):
    model = User
    template_name = 'pages/profile.html'
    context_object_name = 'profile_user'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["offers_published_count"] = self.object.offers.filter(statut="published").count()
        return context
    
    def get_object(self):
        return self.request.user

class ProfileEditView(LoginRequiredMixin, UpdateView):
    model = UserProfile
    form_class = UserProfileForm
    template_name = 'pages/profile_edit.html'
    success_url = reverse_lazy('profile')
    
    def get_object(self):
        profile, created = UserProfile.objects.get_or_create(user=self.request.user)
        return profile
    
    def form_valid(self, form):
        messages.success(self.request, _('Profil mis à jour avec succès !'))
        return super().form_valid(form)

class SettingsView(LoginRequiredMixin, TemplateView):
    template_name = 'pages/settings.html'

# ------------------------
# GESTION DES OFFRES
# ------------------------
class OfferListView(LoginRequiredMixin, ListView):
    model = Offer
    template_name = 'pages/offer_list.html'
    context_object_name = 'offres'
    paginate_by = 12
    
    def get_queryset(self):
        user = self.request.user
        if user.is_actor:
            return Offer.objects.filter(actor=user).order_by('-date_publication')
        else:
            return Offer.objects.filter(statut='published').order_by('-date_publication')

class OfferDetailView(LoginRequiredMixin, DetailView):
    model = Offer
    template_name = 'pages/offer_detail.html'
    context_object_name = 'offer'
    
    def get_object(self):
        obj = super().get_object()
        # Incrémenter le compteur de vues seulement si ce n'est pas l'acteur
        if self.request.user != obj.actor:
            obj.views_count += 1
            obj.save(update_fields=['views_count'])
        return obj
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_entrepreneur:
            context['has_applied'] = Application.objects.filter(
                offer=self.object,
                entrepreneur=self.request.user
            ).exists()
        return context

class OfferCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Offer
    form_class = OfferForm
    template_name = 'pages/offer_form.html'
    success_url = reverse_lazy('offer_list')
    
    def form_valid(self, form):
        form.instance.actor = self.request.user
        action = self.request.POST.get('action', 'draft')
        if action == 'publish':
            form.instance.statut = 'published'
        messages.success(self.request, _('Offre créée avec succès !'))
        return super().form_valid(form)
    
    def test_func(self):
        return self.request.user.is_actor

class OfferUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Offer
    form_class = OfferForm
    template_name = 'pages/offer_form.html'
    success_url = reverse_lazy('offer_list')
    
    def form_valid(self, form):
        action = self.request.POST.get('action', 'draft')
        if action == 'publish':
            form.instance.statut = 'published'
        messages.success(self.request, _('Offre modifiée avec succès !'))
        return super().form_valid(form)
    
    def test_func(self):
        offer = self.get_object()
        return (self.request.user.is_actor and 
                offer.actor == self.request.user and 
                offer.can_be_modified)

class OfferDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Offer
    template_name = 'pages/offer_confirm_delete.html'
    success_url = reverse_lazy('offer_list')
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, _('Offre supprimée avec succès !'))
        return super().delete(request, *args, **kwargs)
    
    def test_func(self):
        offer = self.get_object()
        return (self.request.user.is_actor and 
                offer.actor == self.request.user and 
                offer.can_be_modified)

class OfferPublishView(LoginRequiredMixin, UserPassesTestMixin, View):
    def post(self, request, pk):
        offer = get_object_or_404(Offer, pk=pk)
        if offer.statut == 'draft':
            offer.statut = 'published'
            offer.save()
            messages.success(request, _('Offre publiée avec succès !'))
        return redirect('offer_list')
    
    def test_func(self):
        offer = get_object_or_404(Offer, pk=self.kwargs['pk'])
        return self.request.user.is_actor and offer.actor == self.request.user

# ------------------------
# RECHERCHE ET FILTRAGE
# ------------------------
class OfferSearchView(LoginRequiredMixin, ListView):
    model = Offer
    template_name = 'pages/offer_search.html'
    context_object_name = 'offres'
    paginate_by = 12
    
    def get_queryset(self):
        query = self.request.GET.get('q', '')
        if query:
            return Offer.objects.filter(
                Q(titre__icontains=query) | Q(description__icontains=query),
                statut='published'
            ).order_by('-date_publication')
        return Offer.objects.filter(statut='published').order_by('-date_publication')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q', '')
        return context

class OfferFilterView(LoginRequiredMixin, ListView):
    model = Offer
    template_name = 'pages/offer_filter.html'
    context_object_name = 'offres'
    paginate_by = 12
    
    def get_queryset(self):
        qs = Offer.objects.filter(statut='published')
        
        type_offre = self.request.GET.get('type')
        min_value = self.request.GET.get('min_value')
        max_value = self.request.GET.get('max_value')
        secteur = self.request.GET.get('secteur')
        
        if type_offre:
            qs = qs.filter(type_offre=type_offre)
        if min_value:
            qs = qs.filter(value_cfa__gte=min_value)
        if max_value:
            qs = qs.filter(value_cfa__lte=max_value)
        if secteur:
            qs = qs.filter(actor__profile__secteur__icontains=secteur)
            
        return qs.order_by('-date_publication')

#Histoire des Offres 
class OfferHistoryView(LoginRequiredMixin, DetailView):
    model = Offer
    template_name = 'pages/offer_history.html'
    context_object_name = 'offer'


# ------------------------
# CANDIDATURES
# ------------------------
class ApplicationCreateView(LoginRequiredMixin, CreateView):
    model = Application
    form_class = ApplicationForm
    template_name = 'pages/application_form.html'
    success_url = reverse_lazy('application_list')
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['offer'] = get_object_or_404(Offer, pk=self.kwargs['offer_id'])
        return context

    def form_valid(self, form):
        form.instance.entrepreneur = self.request.user
        form.instance.offer = get_object_or_404(Offer, id=self.kwargs['offer_id'])
        
        # Vérifier si l'utilisateur a déjà postulé
        if Application.objects.filter(
            offer=form.instance.offer,
            entrepreneur=self.request.user
        ).exists():
            messages.error(self.request, _('Vous avez déjà postulé à cette offre.'))
            return redirect('offer_detail', pk=form.instance.offer.pk)
        
        response = super().form_valid(form)
        
        # Créer une notification pour l'acteur
        create_notification(
            user=form.instance.offer.actor,
            type_notification='application',
            titre=_('Nouvelle candidature reçue'),
            message=_('Vous avez reçu une candidature pour l\'offre : {}').format(form.instance.offer.titre)
        )
        
        messages.success(self.request, _('Candidature soumise avec succès !'))
        return response

class ApplicationListView(LoginRequiredMixin, ListView):
    model = Application
    template_name = 'pages/application_list.html'
    context_object_name = 'applications'
    paginate_by = 10

    def get_queryset(self):
        user = self.request.user
        if user.is_actor:
            return Application.objects.filter(offer__actor=user).order_by('-date_soumission')
        elif user.is_entrepreneur:
            return Application.objects.filter(entrepreneur=user).order_by('-date_soumission')
        return Application.objects.none()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Récupérer la queryset complète (non paginée)
        base_queryset = self.get_queryset()

        # Ajouter les compteurs par statut
        context['count_all'] = base_queryset.count()
        context['count_submitted'] = base_queryset.filter(statut='submitted').count()
        context['count_accepted'] = base_queryset.filter(statut='accepted').count()
        context['count_rejected'] = base_queryset.filter(statut='rejected').count()

        return context
    
from django.shortcuts import get_object_or_404

class ApplicationDetailView(LoginRequiredMixin, DetailView):
    model = Application
    template_name = 'pages/application_detail.html'
    context_object_name = 'application'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        application = self.object

        # Vérifie si l'utilisateur a déjà évalué
        context['has_rated'] = application.ratings.filter(auteur=user).exists()

        return context
    
class ApplicationAcceptView(LoginRequiredMixin, View):
    def post(self, request, pk):
        application = get_object_or_404(Application, pk=pk)
        if request.user == application.offer.actor:
            application.statut = 'accepted'
            application.save()
            
            # Créer une notification pour l'entrepreneur
            create_notification(
                user=application.entrepreneur,
                type_notification='application',
                titre=_('Candidature acceptée'),
                message=_('Votre candidature pour l\'offre "{}" a été acceptée !').format(application.offer.titre)
            )
            
            messages.success(request, _('Candidature acceptée avec succès !'))
        return redirect('application_detail', pk=pk)

class ApplicationRejectView(LoginRequiredMixin, View):
    def post(self, request, pk):
        application = get_object_or_404(Application, pk=pk)
        if request.user == application.offer.actor:
            application.statut = 'rejected'
            application.commentaire_acteur = request.POST.get('commentaire', '')
            application.save()
            
            # Créer une notification pour l'entrepreneur
            create_notification(
                user=application.entrepreneur,
                type_notification='application',
                titre=_('Candidature refusée'),
                message=_('Votre candidature pour l\'offre "{}" a été refusée.').format(application.offer.titre)
            )
            
            messages.info(request, _('Candidature refusée.'))
        return redirect('application_detail', pk=pk)

# ------------------------
# RENDEZ-VOUS
# ------------------------
from .models import MeetingSlot
from .forms import MeetingSlotForm
from .utils import create_notification
class MeetingSlotCreateView(LoginRequiredMixin, CreateView):
    model = MeetingSlot
    form_class = MeetingSlotForm
    template_name = 'pages/meeting_form.html'
    success_url = reverse_lazy('application_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['application'] = get_object_or_404(Application, id=self.kwargs['application_id'])
        return context
    
    def form_valid(self, form):
        application = get_object_or_404(Application, id=self.kwargs['application_id'])
        form.instance.application = application
        
        # Générer le QR code
        rdv_data = f"RDV E-Connect\nOffre: {application.offer.titre}\nEntrepreneur: {application.entrepreneur.email}\nActeur: {application.offer.actor.email}\nLieu: {form.cleaned_data['lieu']}\nDate: {form.cleaned_data['date']}\nHeure: {form.cleaned_data['heure']}"
        
        img = qrcode.make(rdv_data)
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        form.instance.qr_code.save(
            f"qr_{application.id}.png",
            File(buffer),
            save=False
        )
        
        response = super().form_valid(form)
        
        # Créer une notification pour l'entrepreneur
        create_notification(
            user=application.entrepreneur,
            type_notification='meeting',
            titre=_('Proposition de rendez-vous'),
            message=_('Un rendez-vous vous a été proposé pour l\'offre "{}"').format(application.offer.titre)
        )
        
        messages.success(self.request, _('Rendez-vous proposé avec succès !'))
        return response

class MeetingSlotConfirmView(LoginRequiredMixin, View):
    def post(self, request, pk):
        rdv = get_object_or_404(MeetingSlot, pk=pk)
        if request.user.is_entrepreneur and rdv.application.entrepreneur == request.user:
            rdv.statut = 'confirmed'
            rdv.save()
            
            # Créer une notification pour l'acteur
            create_notification(
                user=rdv.application.offer.actor,
                type_notification='meeting',
                titre=_('Rendez-vous confirmé'),
                message=_('Le rendez-vous pour l\'offre "{}" a été confirmé.').format(rdv.application.offer.titre)
            )
            
            messages.success(request, _('Rendez-vous confirmé avec succès !'))
        return redirect('application_list')

class MeetingSlotCancelView(LoginRequiredMixin, View):
    def post(self, request, pk):
        rdv = get_object_or_404(MeetingSlot, pk=pk)
        if (request.user == rdv.application.entrepreneur or 
            request.user == rdv.application.offer.actor):
            rdv.statut = 'cancelled'
            rdv.save()
            messages.info(request, _('Rendez-vous annulé.'))
        return redirect('application_list')

# ------------------------
# VALIDATIONS
# ------------------------
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic.edit import CreateView

class ValidationView(LoginRequiredMixin, CreateView):
    model = Validation
    form_class = ValidationForm
    template_name = 'pages/validation_form.html'
    success_url = reverse_lazy('application_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # 🔥 ici on utilise bien le nom du paramètre dans l’URL
        context['application'] = get_object_or_404(
            Application,
            pk=self.kwargs['application_id']  # ou 'pk' selon votre URL
        )
        return context

    def form_valid(self, form):
        application = get_object_or_404(
            Application,
            pk=self.kwargs['application_id']  # idem
        )
        form.instance.application = application
        form.instance.validated_by = self.request.user

        application.offer.statut = 'finalized'
        application.offer.save()

        response = super().form_valid(form)

        create_notification(
            user=application.entrepreneur,
            type_notification='validation',
            titre=_('Accord validé'),
            message=_('Votre accord a été validé pour l\'offre "{}"').format(application.offer.titre)
        )
        messages.success(self.request, _('Accord validé avec succès !'))
        return response
# ------------------------
# ÉVALUATIONS
# ------------------------
class RatingView(LoginRequiredMixin, CreateView):
    model = Rating
    form_class = RatingForm
    template_name = 'pages/rating_form.html'
    success_url = reverse_lazy('application_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['application'] = get_object_or_404(
            Application, pk=self.kwargs['application_id']
        )
        return context

    def form_valid(self, form):
        application = get_object_or_404(
            Application, pk=self.kwargs['application_id']
        )
        form.instance.application = application
        form.instance.auteur = self.request.user
        if self.request.user.is_entrepreneur:
            form.instance.cible = application.offer.actor
        else:
            form.instance.cible = application.entrepreneur

        response = super().form_valid(form)
        messages.success(self.request, _('Évaluation soumise avec succès !'))
        return response
# ------------------------
# NOTIFICATIONS
# ------------------------
class NotificationListView(LoginRequiredMixin, ListView):
    model = Notification
    template_name = 'pages/notification_list.html'
    context_object_name = 'notifications'
    paginate_by = 20
    
    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).order_by('-created_at')

class NotificationReadView(LoginRequiredMixin, View):
    def post(self, request, pk):
        notification = get_object_or_404(Notification, pk=pk, user=request.user)
        notification.is_read = True
        notification.save()
        return JsonResponse({'status': 'success'})

class NotificationMarkAllReadView(LoginRequiredMixin, View):
    def post(self, request):
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        return JsonResponse({'status': 'success'})

# ------------------------
# EXPORTS
# ------------------------
class ExportCSVView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        return self.request.user.is_superuser or self.request.user.is_actor
    
    def get(self, request):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="e-connect-export.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['Offre', 'Entrepreneur', 'Pitch', 'Statut', 'Date'])
        
        if request.user.is_superuser:
            applications = Application.objects.all()
        else:
            applications = Application.objects.filter(offer__actor=request.user)
        
        for app in applications:
            writer.writerow([
                app.offer.titre,
                app.entrepreneur.email,
                app.pitch[:100],
                app.get_statut_display(),
                app.date_soumission.strftime('%Y-%m-%d %H:%M')
            ])
        
        return response

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from io import BytesIO

class ExportPDFView(LoginRequiredMixin, View):
    def get(self, request, pk):
        application = get_object_or_404(Application, pk=pk)

        if (
            request.user != application.entrepreneur
            and request.user != application.offer.actor
            and not request.user.is_superuser
        ):
            return HttpResponse("Non autorisé", status=403)

        buffer = BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter

        p.drawString(100, height - 100, f"Candidature #{application.pk}")
        p.drawString(100, height - 120, f"Offre : {application.offer.titre}")
        p.drawString(100, height - 140, f"Entrepreneur : {application.entrepreneur.email}")
        p.drawString(100, height - 160, f"Date : {application.date_soumission.strftime('%d/%m/%Y')}")
        p.drawString(100, height - 180, f"Pitch : {application.pitch}")

        p.showPage()
        p.save()

        buffer.seek(0)
        response = HttpResponse(buffer, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="candidature_{application.pk}.pdf"'
        return response
class ExportOfferPDFView(LoginRequiredMixin, View):
    def get(self, request, pk):
        offer = get_object_or_404(Offer, pk=pk)
        
        if request.user != offer.actor and not request.user.is_superuser:
            return HttpResponse("Non autorisé", status=403)
        
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'filename="offre_{pk}.pdf"'
        
        # Simple PDF content
        response.write(f"Offre: {offer.titre}\n")
        response.write(f"Acteur: {offer.actor.email}\n")
        response.write(f"Type: {offer.get_type_offre_display()}\n")
        response.write(f"Valeur: {offer.value_cfa} FCFA\n")
        response.write(f"Description: {offer.description}\n")
        
        return response

class DownloadQRView(LoginRequiredMixin, View):
    def get(self, request, pk):
        rdv = get_object_or_404(MeetingSlot, pk=pk)
        
        if (request.user != rdv.application.entrepreneur and 
            request.user != rdv.application.offer.actor):
            return HttpResponse("Non autorisé", status=403)
        
        if rdv.qr_code:
            return FileResponse(
                rdv.qr_code.open(),
                as_attachment=True,
                filename=f"rdv_{pk}_qr.png"
            )
        
        return HttpResponse("QR code non disponible", status=404)

# ------------------------
# DASHBOARD ADMIN
# ------------------------
class AdminDashboardView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = 'pages/admin_dashboard.html'
    
    def test_func(self):
        return self.request.user.is_superuser
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Statistiques générales
        context['total_offres'] = Offer.objects.count()
        context['offres_publiees'] = Offer.objects.filter(statut='published').count()
        context['offres_finalisees'] = Offer.objects.filter(statut='finalized').count()
        context['valeur_totale'] = Offer.objects.aggregate(Sum('value_cfa'))['value_cfa__sum'] or 0
        context['valeur_distribuee'] = Offer.objects.filter(statut='finalized').aggregate(Sum('value_cfa'))['value_cfa__sum'] or 0
        context['candidatures'] = Application.objects.count()
        context['validations'] = Validation.objects.count()
        context['total_users'] = User.objects.count()
        context['acteurs'] = User.objects.filter(is_actor=True).count()
        context['entrepreneurs'] = User.objects.filter(is_entrepreneur=True).count()
        
        # Données pour les graphiques
        context['offers_by_type'] = list(
            Offer.objects.values('type_offre').annotate(count=Count('id'))
        )
        context['applications_by_status'] = list(
            Application.objects.values('statut').annotate(count=Count('id'))
        )
        
        return context

# ------------------------
# API ENDPOINTS
# ------------------------
class StatsAPIView(LoginRequiredMixin, View):
    def get(self, request):
        user = request.user
        data = {}
        
        if user.is_actor:
            data = {
                'offers_count': Offer.objects.filter(actor=user).count(),
                'published_offers': Offer.objects.filter(actor=user, statut='published').count(),
                'applications_received': Application.objects.filter(offer__actor=user).count(),
                'meetings_scheduled': MeetingSlot.objects.filter(application__offer__actor=user).count(),
            }
        elif user.is_entrepreneur:
            data = {
                'applications_sent': Application.objects.filter(entrepreneur=user).count(),
                'applications_accepted': Application.objects.filter(entrepreneur=user, statut='accepted').count(),
                'meetings_scheduled': MeetingSlot.objects.filter(application__entrepreneur=user).count(),
                'available_offers': Offer.objects.filter(statut='published').count(),
            }
        
        return JsonResponse(data)

class ChartDataAPIView(LoginRequiredMixin, View):
    def get(self, request):
        chart_type = request.GET.get('type', 'offers_by_type')
        user = request.user
        
        if chart_type == 'offers_by_type' and user.is_actor:
            data = list(
                Offer.objects.filter(actor=user).values('type_offre').annotate(count=Count('id'))
            )
        elif chart_type == 'applications_by_month' and user.is_actor:
            # Données des 6 derniers mois
            data = list(
                Application.objects.filter(offer__actor=user)
                .annotate(month=TruncMonth('date_soumission'))
                .values('month').annotate(count=Count('id')).order_by('month')
            )
        elif chart_type == 'applications_by_status' and user.is_entrepreneur:
            data = list(
                Application.objects.filter(entrepreneur=user)
                .values('statut').annotate(count=Count('id'))
            )
        else:
            data = []
        
        return JsonResponse({'data': data})

# ------------------------
# PAGES D'ERREUR
# ------------------------
def handler404(request, exception):
    return render(request, 'pages/404.html', status=404)

def handler500(request):
    return render(request, 'pages/500.html', status=500)

def handler403(request, exception):
    return render(request, 'pages/403.html', status=403)

def handler400(request, exception):
    return render(request, 'pages/400.html', status=400)
