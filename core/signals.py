"""
Signals for automatic cache invalidation.
Clears cache when articles, categories, etc. are updated.
"""

from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.core.cache import cache


def clear_all_cache():
    """Clear entire cache - use when major changes happen."""
    cache.clear()


@receiver(post_save, sender='news.Article')
@receiver(post_delete, sender='news.Article')
def article_changed(sender, instance, **kwargs):
    """Clear cache when articles change."""
    clear_all_cache()


@receiver(post_save, sender='news.BreakingNews')
@receiver(post_delete, sender='news.BreakingNews')
def breaking_news_changed(sender, instance, **kwargs):
    """Clear cache when breaking news changes."""
    clear_all_cache()


@receiver(post_save, sender='categories.Category')
@receiver(post_delete, sender='categories.Category')
def category_changed(sender, instance, **kwargs):
    """Clear cache when categories change."""
    clear_all_cache()


@receiver(post_save, sender='advertisements.Advertisement')
@receiver(post_delete, sender='advertisements.Advertisement')
def advertisement_changed(sender, instance, **kwargs):
    """Clear cache when ads change."""
    clear_all_cache()


@receiver(post_save, sender='core.SiteSettings')
def settings_changed(sender, instance, **kwargs):
    """Clear cache when site settings change."""
    clear_all_cache()