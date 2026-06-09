from django.urls import path
from . import views
urlpatterns = [
    path('', views.clash_home, name='clash_home'),
    path('inquiry/', views.clash_inquiry, name='clash_inquiry'),
    path('my/', views.my_clashes, name='my_clashes'),
    path('challenge/<str:player_id>/', views.clash_challenge, name='clash_challenge'),
    path('respond/<str:challenge_id>/', views.clash_respond, name='clash_respond'),
]
