"""
Pages URL patterns.
"""

from django.urls import path
from . import views

app_name = 'pages'

urlpatterns = [
    # Frontend
    path('contact/', views.contact_view, name='contact'),
    path('newsletter/subscribe/', views.newsletter_subscribe, name='newsletter_subscribe'),
    path('<slug:slug>/', views.page_detail, name='page_detail'),

    # Dashboard - Static Pages
    path('dashboard/pages/', views.dashboard_page_list, name='dashboard_page_list'),
    path('dashboard/pages/create/', views.dashboard_page_create, name='dashboard_page_create'),
    path('dashboard/pages/<int:page_id>/edit/', views.dashboard_page_edit, name='dashboard_page_edit'),
    path('dashboard/pages/<int:page_id>/delete/', views.dashboard_page_delete, name='dashboard_page_delete'),

    # Dashboard - Contact Messages
    path('dashboard/messages/', views.dashboard_message_list, name='dashboard_message_list'),
    path('dashboard/messages/<int:message_id>/', views.dashboard_message_detail, name='dashboard_message_detail'),
    path('dashboard/messages/<int:message_id>/delete/', views.dashboard_message_delete, name='dashboard_message_delete'),

    # Dashboard - Newsletter
    path('dashboard/newsletter/', views.dashboard_newsletter_list, name='dashboard_newsletter_list'),
    path('dashboard/newsletter/<int:sub_id>/delete/', views.dashboard_newsletter_delete, name='dashboard_newsletter_delete'),
]