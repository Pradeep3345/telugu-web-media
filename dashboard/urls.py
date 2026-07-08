"""
Dashboard URL patterns.
"""

from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_index, name='index'),
    path('clear-cache/', views.clear_cache_view, name='clear_cache'),
]