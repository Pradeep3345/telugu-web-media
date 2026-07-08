"""
Advertisement URL patterns.
"""

from django.urls import path
from . import views

app_name = 'advertisements'

urlpatterns = [
    # Dashboard URLs
    path('', views.ad_list, name='ad_list'),
    path('create/', views.ad_create, name='ad_create'),
    path('<int:ad_id>/edit/', views.ad_edit, name='ad_edit'),
    path('<int:ad_id>/delete/', views.ad_delete, name='ad_delete'),
    path('<int:ad_id>/toggle/', views.ad_quick_toggle, name='ad_quick_toggle'),
    path('bulk-action/', views.ad_bulk_action, name='ad_bulk_action'),
    path('analytics/', views.ad_analytics, name='ad_analytics'),

    # Public tracking URLs
    path('click/<int:ad_id>/', views.ad_click, name='ad_click'),
    path('impression/<int:ad_id>/', views.ad_impression, name='ad_impression'),
]