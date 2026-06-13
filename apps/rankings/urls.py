from django.urls import path
from . import views
urlpatterns = [
    path('', views.rankings_overall, name='rankings'),
]
