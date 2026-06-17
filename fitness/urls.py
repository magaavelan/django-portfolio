# fitness/urls.py
from django.urls import path
from . import views
from .views_api import api_fitform

app_name = 'fitness'

urlpatterns = [
    # API route for frontend JSON requests
    path('api/fitform/', api_fitform, name='api_fitform'),
    # Standard route for page rendering
    path('fitform/', views.fitform_optimizer, name='fitform'),
]

