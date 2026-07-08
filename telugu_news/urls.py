"""
URL Configuration for Telugu Web Media News Portal.
"""

from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path, include
from django.contrib.sitemaps.views import sitemap, index as sitemap_index

from core.sitemaps import (
    StaticViewSitemap,
    ArticleSitemap,
    CategorySitemap,
    DistrictSitemap,
    TagSitemap,
    GoogleNewsSitemap,
)
from core.feeds import LatestNewsFeed, CategoryFeed
from core.views import robots_txt

# Sitemaps configuration
sitemaps = {
    'static': StaticViewSitemap,
    'articles': ArticleSitemap,
    'categories': CategorySitemap,
    'districts': DistrictSitemap,
    'tags': TagSitemap,
}

# Google News only
news_sitemaps = {
    'news': GoogleNewsSitemap,
}

urlpatterns = [
    # Django built-in admin (hidden URL for safety)
    path('django-secret-admin-panel/', admin.site.urls),

    path('ckeditor5/', include('django_ckeditor_5.urls')),

    # ============================================================
    # SEO URLs
    # ============================================================
    path('robots.txt', robots_txt, name='robots_txt'),
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps},
         name='django.contrib.sitemaps.views.sitemap'),
    path('sitemap-news.xml', sitemap, {'sitemaps': news_sitemaps},
         name='news_sitemap'),
    path('feed/', LatestNewsFeed(), name='rss_feed'),
    path('feed/category/<slug:slug>/', CategoryFeed(), name='category_feed'),

    # ============================================================
    # APP URLs
    # ============================================================
    # Custom admin login
    path('admin/', include('accounts.urls', namespace='accounts')),

    path('dashboard/', include('dashboard.urls', namespace='dashboard')),
    path('dashboard/advertisements/', include('advertisements.urls', namespace='advertisements')),
    path('dashboard/categories/', include('categories.urls', namespace='categories')),

    path('gallery/', include('gallery.urls', namespace='gallery')),
    path('page/', include('pages.urls', namespace='pages')),

    # News URLs (last)
    path('', include('news.urls', namespace='news')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

handler404 = 'core.views.error_404'
handler500 = 'core.views.error_500'