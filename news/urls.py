"""
News URL patterns.
"""

from django.urls import path, re_path
from . import views

app_name = 'news'

urlpatterns = [
    # ============================================================
    # FRONTEND URLS
    # ============================================================
    path('', views.home, name='home'),

    # Search
    path('search/', views.search_view, name='search'),
    # Search suggestions (AJAX)
    path('search-suggestions/', views.search_suggestions, name='search_suggestions'),

    # All articles
    path('articles/', views.all_articles_view, name='all_articles'),

    # Archive
    path('archive/', views.archive_view, name='archive'),
    path('archive/<int:year>/', views.archive_view, name='archive_year'),
    path('archive/<int:year>/<int:month>/', views.archive_view, name='archive_month'),

    # ============================================================
    # DASHBOARD - Article Management
    # ============================================================
    path('dashboard/articles/',
         views.article_list, name='article_list'),

    path('dashboard/articles/create/',
         views.article_create, name='article_create'),

    path('dashboard/articles/<int:article_id>/edit/',
         views.article_edit, name='article_edit'),

    path('dashboard/articles/<int:article_id>/delete/',
         views.article_delete, name='article_delete'),

    path('dashboard/articles/bulk-action/',
         views.article_bulk_action, name='article_bulk_action'),

    path('dashboard/articles/<int:article_id>/quick-toggle/',
         views.article_quick_toggle, name='article_quick_toggle'),

    path('dashboard/articles/gallery-image/<int:image_id>/delete/',
         views.delete_gallery_image, name='delete_gallery_image'),

    path('dashboard/articles/get-subcategories/',
         views.get_subcategories, name='get_subcategories'),

    # ============================================================
    # DASHBOARD - Breaking News
    # ============================================================
    path('dashboard/breaking-news/',
         views.breaking_news_list, name='breaking_news_list'),

    path('dashboard/breaking-news/create/',
         views.breaking_news_create, name='breaking_news_create'),

    path('dashboard/breaking-news/<int:breaking_id>/edit/',
         views.breaking_news_edit, name='breaking_news_edit'),

    path('dashboard/breaking-news/<int:breaking_id>/delete/',
         views.breaking_news_delete, name='breaking_news_delete'),

    # ============================================================
    # FRONTEND - Article Detail (Telugu slug support)
    # ============================================================
    re_path(r'^article/(?P<slug>[-\w\u0C00-\u0C7F]+)/$',
            views.article_detail, name='article_detail'),

    # ============================================================
    # FRONTEND - Category (Telugu slug support)
    # ============================================================
    re_path(r'^category/(?P<slug>[-\w\u0C00-\u0C7F]+)/$',
            views.category_view, name='category'),

    # ============================================================
    # FRONTEND - District
    # ============================================================
    re_path(r'^district/(?P<slug>[-\w\u0C00-\u0C7F]+)/$',
            views.district_view, name='district'),

    # ============================================================
    # FRONTEND - Tag
    # ============================================================
    re_path(r'^tag/(?P<slug>[-\w\u0C00-\u0C7F]+)/$',
            views.tag_view, name='tag'),
]