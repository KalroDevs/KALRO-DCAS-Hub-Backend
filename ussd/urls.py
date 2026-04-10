# apps/ussd/urls.py
from django.urls import path
from .handler import USSDGatewayView

app_name = 'ussd'

urlpatterns = [
    path('gateway/', USSDGatewayView.as_view(), name='gateway'),
]