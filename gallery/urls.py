"""
Gallery URL patterns.
"""

from django.urls import path
from . import views

app_name = 'gallery'

urlpatterns = [
    # Frontend - Photo Gallery
    path('photos/', views.photo_gallery_list, name='photo_list'),
    path('photos/<slug:slug>/', views.photo_gallery_detail, name='photo_detail'),

    # Frontend - Videos
    path('videos/', views.video_list, name='video_list'),
    path('videos/<slug:slug>/', views.video_detail, name='video_detail'),

    # Dashboard - Photo Gallery
    path('dashboard/photos/', views.dashboard_photo_list, name='dashboard_photo_list'),
    path('dashboard/photos/create/', views.dashboard_photo_create, name='dashboard_photo_create'),
    path('dashboard/photos/<int:gallery_id>/edit/', views.dashboard_photo_edit, name='dashboard_photo_edit'),
    path('dashboard/photos/<int:gallery_id>/delete/', views.dashboard_photo_delete, name='dashboard_photo_delete'),
    path('dashboard/photos/image/<int:image_id>/delete/', views.dashboard_gallery_image_delete, name='dashboard_gallery_image_delete'),

    # Dashboard - Videos
    path('dashboard/videos/', views.dashboard_video_list, name='dashboard_video_list'),
    path('dashboard/videos/create/', views.dashboard_video_create, name='dashboard_video_create'),
    path('dashboard/videos/<int:video_id>/edit/', views.dashboard_video_edit, name='dashboard_video_edit'),
    path('dashboard/videos/<int:video_id>/delete/', views.dashboard_video_delete, name='dashboard_video_delete'),
]