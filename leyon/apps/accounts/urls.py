from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.player_register, name='player_register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.player_profile, name='player_profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('my/tournaments/', views.my_tournaments, name='my_tournaments'),
    path('my/payments/', views.my_payments, name='my_payments'),
    path('my/notifications/', views.my_notifications, name='my_notifications'),
    path('players/<str:player_id>/', views.public_player_profile, name='public_player_profile'),
]
