from django.urls import path
from . import views

urlpatterns = [
    path('', views.live_all, name='live_all'),
    path('<int:match_id>/', views.live_detail, name='live_detail'),
]
