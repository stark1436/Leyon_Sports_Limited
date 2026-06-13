from django.urls import path
from . import views
urlpatterns = [
    path('', views.academy_list, name='academy_list'),
    path('register/', views.academy_register, name='academy_register'),
    path('<slug:slug>/', views.academy_detail, name='academy_detail'),
]
