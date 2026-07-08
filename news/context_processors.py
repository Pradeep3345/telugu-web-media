"""
News-related context processors.
"""

from django.utils import timezone


def breaking_news_processor(request):
    """
    Make active breaking news available in all templates.
    """
    breaking_news_items = []

    try:
        from news.models import BreakingNews
        from django.db.models import Q

        now = timezone.now()
        breaking_news_items = BreakingNews.objects.filter(
            is_active=True
        ).filter(
            Q(expires_at__isnull=True) | Q(expires_at__gte=now)
        ).select_related('article').order_by('order', '-created_at')[:10]
    except Exception:
        pass

    return {
        'breaking_news_items': breaking_news_items,
    }