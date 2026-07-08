"""
Custom context processors for Telugu Web Media.
These make variables available in ALL templates automatically.
"""

from django.conf import settings


def site_settings(request):
    """
    Makes site-wide settings available in every template.
    """
    # Get site settings model instance
    site_settings_obj = None
    try:
        from core.models import SiteSettings
        site_settings_obj = SiteSettings.get_settings()
    except Exception:
        pass

    # Attach to request for easy access
    request.site_settings = site_settings_obj

    return {
        'SITE_NAME': getattr(settings, 'SITE_NAME', 'తెలుగు Web మీడియా'),
        'SITE_TAGLINE': getattr(settings, 'SITE_TAGLINE', 'మన ఊరు • మన వార్త'),
        'SITE_DESCRIPTION': getattr(settings, 'SITE_DESCRIPTION', ''),
        'SITE_KEYWORDS': getattr(settings, 'SITE_KEYWORDS', ''),
        'SITE_EMAIL': getattr(settings, 'SITE_EMAIL', ''),
        'SITE_PHONE': getattr(settings, 'SITE_PHONE', ''),
        'SITE_ADDRESS': getattr(settings, 'SITE_ADDRESS', ''),
        'DEBUG': settings.DEBUG,
        'site_settings': site_settings_obj,
    }