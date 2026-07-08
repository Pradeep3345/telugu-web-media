"""
Sitemaps for SEO - helps Google discover all pages.
"""

from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from news.models import Article
from categories.models import Category, District
from news.models import Tag


class StaticViewSitemap(Sitemap):
    """Sitemap for static pages."""
    priority = 1.0
    changefreq = 'daily'

    def items(self):
        return ['news:home', 'news:all_articles', 'news:archive']

    def location(self, item):
        return reverse(item)


class ArticleSitemap(Sitemap):
    """Sitemap for all published articles."""
    changefreq = 'weekly'
    priority = 0.8
    protocol = 'http'  # Change to 'https' in production

    def items(self):
        return Article.objects.filter(status='published').order_by('-published_at')

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return obj.get_absolute_url()


class CategorySitemap(Sitemap):
    """Sitemap for category pages."""
    changefreq = 'daily'
    priority = 0.9

    def items(self):
        return Category.objects.filter(is_active=True)

    def location(self, obj):
        return obj.get_absolute_url()

    def lastmod(self, obj):
        return obj.updated_at


class DistrictSitemap(Sitemap):
    """Sitemap for district pages."""
    changefreq = 'daily'
    priority = 0.7

    def items(self):
        return District.objects.filter(is_active=True)

    def location(self, obj):
        return reverse('news:district', kwargs={'slug': obj.slug})


class TagSitemap(Sitemap):
    """Sitemap for tag pages."""
    changefreq = 'weekly'
    priority = 0.6

    def items(self):
        return Tag.objects.all()

    def location(self, obj):
        return reverse('news:tag', kwargs={'slug': obj.slug})


class GoogleNewsSitemap(Sitemap):
    """
    Special Google News sitemap (last 2 days only).
    Submitted to Google News Publisher Center.
    """
    changefreq = 'always'
    priority = 1.0

    def items(self):
        from datetime import timedelta
        from django.utils import timezone
        two_days_ago = timezone.now() - timedelta(days=2)
        return Article.objects.filter(
            status='published',
            published_at__gte=two_days_ago
        ).order_by('-published_at')

    def lastmod(self, obj):
        return obj.published_at

    def location(self, obj):
        return obj.get_absolute_url()