from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('faq/', views.faq, name='faq'),
    path('terms/', views.static_page, {'slug': 'terms'}, name='terms'),
    path('privacy/', views.static_page, {'slug': 'privacy'}, name='privacy'),
    path('refund/', views.static_page, {'slug': 'refund'}, name='refund'),
    path('careers/', views.static_page, {'slug': 'careers'}, name='careers'),
    path('partner-with-us/', views.static_page, {'slug': 'partner'}, name='partner'),
    path('sponsorship/', views.static_page, {'slug': 'sponsorship'}, name='sponsorship'),
]
