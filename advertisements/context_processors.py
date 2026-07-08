"""
Advertisement context processor - makes ads available in all templates.
"""

from django.utils import timezone


def advertisements_processor(request):
    """
    Load active advertisements for different positions.
    Available in templates as {{ header_ads }}, {{ sidebar_ads }}, etc.
    """
    # Initialize empty lists
    header_ads = []
    header_below_ads = []
    homepage_top_ads = []
    homepage_middle_ads = []
    homepage_bottom_ads = []
    sidebar_ads = []
    sidebar_bottom_ads = []
    between_ads = []
    article_top_ads = []
    article_bottom_ads = []
    article_sidebar_ads = []
    category_top_ads = []
    footer_ads = []
    popup_ads = []
    ticker_ads = []

    try:
        from advertisements.models import Advertisement
        from django.db.models import Q

        now = timezone.now()

        # Get ALL active ads (with no end date OR end date in future)
        active_ads = Advertisement.objects.filter(
            is_active=True,
            start_date__lte=now,
        ).filter(
            Q(end_date__isnull=True) | Q(end_date__gte=now)
        ).order_by('order')

        # Filter by position
        header_ads = list(active_ads.filter(position='header'))
        header_below_ads = list(active_ads.filter(position='header_below'))
        homepage_top_ads = list(active_ads.filter(position='homepage_top'))
        homepage_middle_ads = list(active_ads.filter(position='homepage_middle'))
        homepage_bottom_ads = list(active_ads.filter(position='homepage_bottom'))
        sidebar_ads = list(active_ads.filter(position='sidebar'))
        sidebar_bottom_ads = list(active_ads.filter(position='sidebar_bottom'))
        between_ads = list(active_ads.filter(position='between_articles'))
        article_top_ads = list(active_ads.filter(position='article_top'))
        article_bottom_ads = list(active_ads.filter(position='article_bottom'))
        article_sidebar_ads = list(active_ads.filter(position='article_sidebar'))
        category_top_ads = list(active_ads.filter(position='category_top'))
        footer_ads = list(active_ads.filter(position='footer'))
        popup_ads = list(active_ads.filter(position='popup'))
        ticker_ads = list(active_ads.filter(position='ticker'))

    except Exception as e:
        print(f"Ad processor error: {e}")

    return {
        'header_ads': header_ads,
        'header_below_ads': header_below_ads,
        'homepage_top_ads': homepage_top_ads,
        'homepage_middle_ads': homepage_middle_ads,
        'homepage_bottom_ads': homepage_bottom_ads,
        'sidebar_ads': sidebar_ads,
        'sidebar_bottom_ads': sidebar_bottom_ads,
        'between_ads': between_ads,
        'article_top_ads': article_top_ads,
        'article_bottom_ads': article_bottom_ads,
        'article_sidebar_ads': article_sidebar_ads,
        'category_top_ads': category_top_ads,
        'footer_ads': footer_ads,
        'popup_ads': popup_ads,
        'ticker_ads': ticker_ads,
    }