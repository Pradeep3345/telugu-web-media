"""
RSS feeds for news readers (Feedly, Inoreader, etc.)
"""

from django.contrib.syndication.views import Feed
from django.urls import reverse
from django.utils.feedgenerator import Rss201rev2Feed
from django.conf import settings
from news.models import Article
from categories.models import Category


class LatestNewsFeed(Feed):
    """RSS feed for all latest news."""
    title = "తెలుగు Web మీడియా - తాజా వార్తలు"
    link = "/"
    description = "తాజా తెలుగు వార్తలు, రాజకీయాలు, సినిమా, క్రీడలు"
    language = 'te'

    def items(self):
        return Article.objects.filter(
            status='published'
        ).order_by('-published_at')[:25]

    def item_title(self, item):
        return item.title

    def item_description(self, item):
        return item.short_description

    def item_link(self, item):
        return item.get_absolute_url()

    def item_pubdate(self, item):
        return item.published_at

    def item_author_name(self, item):
        if item.author:
            return item.author.profile.full_name or item.author.username
        return 'తెలుగు Web మీడియా'

    def item_categories(self, item):
        return [item.category.name]


class CategoryFeed(Feed):
    """RSS feed for a specific category."""

    def get_object(self, request, slug):
        return Category.objects.get(slug=slug, is_active=True)

    def title(self, obj):
        return f"తెలుగు Web మీడియా - {obj.name}"

    def link(self, obj):
        return obj.get_absolute_url()

    def description(self, obj):
        return f"{obj.name} యొక్క తాజా వార్తలు"

    def items(self, obj):
        return Article.objects.filter(
            category=obj,
            status='published'
        ).order_by('-published_at')[:25]

    def item_title(self, item):
        return item.title

    def item_description(self, item):
        return item.short_description

    def item_link(self, item):
        return item.get_absolute_url()

    def item_pubdate(self, item):
        return item.published_at