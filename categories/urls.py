"""
Categories URL patterns.
"""

from django.urls import path
from . import views

app_name = 'categories'

urlpatterns = [
    # Categories
    path('', views.category_list, name='category_list'),
    path('create/', views.category_create, name='category_create'),
    path('<int:category_id>/edit/', views.category_edit, name='category_edit'),
    path('<int:category_id>/delete/', views.category_delete, name='category_delete'),
    path('<int:category_id>/toggle/', views.category_toggle, name='category_toggle'),
    path('reorder/', views.category_reorder, name='category_reorder'),

    # Sub-Categories
    path('subcategories/', views.subcategory_list, name='subcategory_list'),
    path('subcategories/create/', views.subcategory_create, name='subcategory_create'),
    path('subcategories/<int:sub_id>/edit/', views.subcategory_edit, name='subcategory_edit'),
    path('subcategories/<int:sub_id>/delete/', views.subcategory_delete, name='subcategory_delete'),

    # Districts
    path('districts/', views.district_list, name='district_list'),
    path('districts/create/', views.district_create, name='district_create'),
    path('districts/<int:district_id>/edit/', views.district_edit, name='district_edit'),
    path('districts/<int:district_id>/delete/', views.district_delete, name='district_delete'),

    # Tags
    path('tags/', views.tag_list, name='tag_list'),
    path('tags/<int:tag_id>/edit/', views.tag_edit, name='tag_edit'),
    path('tags/<int:tag_id>/delete/', views.tag_delete, name='tag_delete'),
    path('tags/bulk-delete-unused/', views.tag_bulk_delete, name='tag_bulk_delete'),
]