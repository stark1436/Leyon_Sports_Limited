from django.urls import path
from . import views

urlpatterns = [
    path('', views.tournament_list, name='tournament_list'),
    path('<slug:slug>/', views.tournament_detail, name='tournament_detail'),
    path('<slug:slug>/register/', views.tournament_register, name='tournament_register'),
]
