"""
Category context processor - makes categories available in all templates.
"""


def categories_processor(request):
    """
    Load active categories for navigation menu.
    """
    nav_categories = []

    try:
        from categories.models import Category
        from django.db.models import Count, Q

        nav_categories = Category.objects.filter(
            is_active=True,
            show_in_menu=True
        ).annotate(
            published_count=Count('articles', filter=Q(articles__status='published'))
        ).order_by('order')
    except Exception:
        nav_categories = []

    return {
        'nav_categories': nav_categories,
    }