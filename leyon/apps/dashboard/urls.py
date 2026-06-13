"""Dashboard URLs."""
from django.urls import path
from . import views

urlpatterns = [
    # Home
    path('', views.home, name='dashboard_home'),
    
    # Analytics
    path('analytics/', views.analytics, name='dashboard_analytics'),
    path('api/analytics/revenue/', views.analytics_revenue_api, name='dashboard_api_revenue'),
    path('api/analytics/sport/', views.analytics_sport_api, name='dashboard_api_sport'),
    path('api/analytics/player-growth/', views.analytics_player_growth_api, name='dashboard_api_player_growth'),
    path('api/analytics/profit/', views.analytics_profit_api, name='dashboard_api_profit'),
    
    # Tournaments
    path('tournaments/', views.tournaments_list, name='dashboard_tournaments'),
    path('tournaments/new/', views.tournament_create, name='dashboard_tournament_create'),
    path('tournaments/<slug:slug>/', views.tournament_detail, name='dashboard_tournament_detail'),
    path('tournaments/<slug:slug>/edit/', views.tournament_edit, name='dashboard_tournament_edit'),
    path('tournaments/<slug:slug>/delete/', views.tournament_delete, name='dashboard_tournament_delete'),
    path('tournaments/<slug:slug>/approve/', views.tournament_approve, name='dashboard_tournament_approve'),
    
    # Players
    path('players/', views.players_list, name='dashboard_players'),
    path('players/<str:player_id>/', views.player_detail, name='dashboard_player_detail'),
    
    # Payments
    path('payments/', views.payments_list, name='dashboard_payments'),
    path('payments/<str:txn_id>/retry-whatsapp/', views.payment_retry_whatsapp, name='dashboard_payment_retry_whatsapp'),
    
    # Registrations
    path('registrations/', views.registrations_list, name='dashboard_registrations'),
    path('registrations/<int:reg_id>/approve/', views.registration_approve, name='dashboard_registration_approve'),
    path('registrations/<int:reg_id>/mark-paid/', views.registration_mark_paid, name='dashboard_registration_mark_paid'),
    
    # Live scores
    path('live/', views.live_scores, name='dashboard_live'),
    path('live/<int:match_id>/', views.live_match_input, name='dashboard_live_match'),
    
    # Hero Media
    path('hero/', views.hero_media, name='dashboard_hero'),
    path('hero/video/', views.hero_video_edit, name='dashboard_hero_video'),
    path('hero/slide/add/', views.hero_slide_add, name='dashboard_hero_slide_add'),
    path('hero/slide/<int:slide_id>/delete/', views.hero_slide_delete, name='dashboard_hero_slide_delete'),
    
    # Settings
    path('settings/', views.settings_view, name='dashboard_settings'),
    path('integrations/', views.integrations, name='dashboard_integrations'),
    path('integrations/save/', views.integration_save, name='dashboard_integration_save'),
    
    # Exports
    path('exports/', views.exports_home, name='dashboard_exports'),
    path('exports/payments/<str:format>/', views.export_payments, name='dashboard_export_payments'),
    path('exports/players/<str:format>/', views.export_players, name='dashboard_export_players'),
    path('exports/tournaments/<str:format>/', views.export_tournaments, name='dashboard_export_tournaments'),
    path('exports/registrations/<str:format>/', views.export_registrations, name='dashboard_export_registrations'),
]
