from django.urls import path
from . import views

urlpatterns = [
    # Home
    path('', views.HomeView.as_view(), name='home'),
    
    # Authentication
    path('auth/', views.AuthCombinedView.as_view(), name='auth_combined'),
    path('auth/login/', views.AuthCombinedView.as_view(), name='login'),
    path('auth/register/', views.AuthCombinedView.as_view(), name='register'),
    path('auth/logout/', views.CustomLogoutView.as_view(), name='logout'),
    
    # Dashboard
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
    
    # Profile
    path('profile/', views.ProfileView.as_view(), name='profile'),
    path('profile/edit/', views.ProfileEditView.as_view(), name='profile_edit'),
    path('settings/', views.SettingsView.as_view(), name='settings'),
    
    # Offers
    path('offers/', views.OfferListView.as_view(), name='offer_list'),
    path('offers/create/', views.OfferCreateView.as_view(), name='offer_create'),
    path('offers/<int:pk>/', views.OfferDetailView.as_view(), name='offer_detail'),
    path('offers/<int:pk>/edit/', views.OfferUpdateView.as_view(), name='offer_update'),
    path('offers/<int:pk>/delete/', views.OfferDeleteView.as_view(), name='offer_delete'),
    path('offers/<int:pk>/publish/', views.OfferPublishView.as_view(), name='offer_publish'),
    path('offers/search/', views.OfferSearchView.as_view(), name='offer_search'),
    path('offers/filter/', views.OfferFilterView.as_view(), name='offer_filter'),
    path('offers/<int:pk>/history/', views.OfferHistoryView.as_view(), name='offer_history'),
    # Applications
    path('offers/<int:offer_id>/apply/', views.ApplicationCreateView.as_view(), name='application_create'),
    path('applications/', views.ApplicationListView.as_view(), name='application_list'),
    path('applications/<int:pk>/', views.ApplicationDetailView.as_view(), name='application_detail'),
    path('applications/<int:pk>/accept/', views.ApplicationAcceptView.as_view(), name='application_accept'),
    path('applications/<int:pk>/reject/', views.ApplicationRejectView.as_view(), name='application_reject'),
    
    # Meetings
    path('applications/<int:application_id>/meeting/', views.MeetingSlotCreateView.as_view(), name='meeting_create'),
    path('meetings/<int:pk>/confirm/', views.MeetingSlotConfirmView.as_view(), name='meeting_confirm'),
    path('meetings/<int:pk>/cancel/', views.MeetingSlotCancelView.as_view(), name='meeting_cancel'),
    
    # Validations
    path('applications/<int:application_id>/validate/',views.ValidationView.as_view(),name='application_validate'),
    
    # Ratings
    path(
        'applications/<int:application_id>/rate/',
        views.RatingView.as_view(),
        name='application_rate'
    ),
    
    # Notifications
    path('notifications/', views.NotificationListView.as_view(), name='notification_list'),
    path('notifications/<int:pk>/read/', views.NotificationReadView.as_view(), name='notification_read'),
    path('notifications/mark-all-read/', views.NotificationMarkAllReadView.as_view(), name='notification_mark_all_read'),
    
    # Exports
    path('applications/<int:pk>/export/pdf/', views.ExportPDFView.as_view(), name='export_application_pdf'),
    path('export/csv/', views.ExportCSVView.as_view(), name='export_csv'),
    path('export/pdf/<int:pk>/', views.ExportPDFView.as_view(), name='export_pdf'),
    path('export/offer-pdf/<int:pk>/', views.ExportOfferPDFView.as_view(), name='export_offer_pdf'),
    path('download/qr/<int:pk>/', views.DownloadQRView.as_view(), name='download_qr'),
    
    # Admin
    path('admin-dashboard/', views.AdminDashboardView.as_view(), name='admin_dashboard'),
    
    # API
    path('api/stats/', views.StatsAPIView.as_view(), name='api_stats'),
    path('api/chart-data/', views.ChartDataAPIView.as_view(), name='api_chart_data'),
]
