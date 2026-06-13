from django.urls import path
from . import views
urlpatterns = [
    path('initiate/<int:registration_id>/', views.payment_initiate, name='payment_initiate'),
    path('mock-confirm/<str:txn_id>/', views.payment_mock_confirm, name='payment_mock_confirm'),
    path('receipt/<str:txn_id>/', views.payment_receipt, name='payment_receipt'),
]
