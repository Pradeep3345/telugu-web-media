"""
Custom template tags and filters for Telugu Web Media.
Usage in templates: {% load telugu_tags %}
"""

from django import template
from django.utils.safestring import mark_safe
from core.utils import format_telugu_date, truncate_text

register = template.Library()


@register.filter(name='telugu_date')
def telugu_date_filter(date_obj):
    """
    Convert date to Telugu format.
    Usage: {{ article.published_at|telugu_date }}
    """
    if date_obj:
        return format_telugu_date(date_obj)
    return ''


@register.filter(name='truncate_telugu')
def truncate_telugu_filter(text, length=150):
    """
    Truncate Telugu text safely.
    Usage: {{ article.content|truncate_telugu:100 }}
    """
    return truncate_text(str(text), int(length))


@register.filter(name='reading_time')
def reading_time_filter(text):
    """
    Calculate reading time in minutes.
    Average reading speed: 200 words per minute for Telugu.
    Usage: {{ article.content|reading_time }}
    """
    word_count = len(str(text).split())
    minutes = max(1, round(word_count / 200))
    return f"{minutes} నిమిషాలు"


@register.simple_tag
def telugu_number(number):
    """
    Convert English numbers to Telugu numerals.
    Usage: {% telugu_number 12345 %}
    """
    telugu_digits = {
        '0': '౦', '1': '౧', '2': '౨', '3': '౩', '4': '౪',
        '5': '౫', '6': '౬', '7': '౭', '8': '౮', '9': '౯'
    }
    return ''.join(telugu_digits.get(d, d) for d in str(number))


@register.filter(name='time_ago')
def time_ago_filter(date_obj):
    """
    Show time ago in Telugu.
    Usage: {{ article.published_at|time_ago }}
    """
    from django.utils import timezone
    now = timezone.now()

    if not date_obj:
        return ''

    diff = now - date_obj
    seconds = diff.total_seconds()

    if seconds < 60:
        return 'ఇప్పుడే'
    elif seconds < 3600:
        minutes = int(seconds // 60)
        return f"{minutes} నిమిషాల క్రితం"
    elif seconds < 86400:
        hours = int(seconds // 3600)
        return f"{hours} గంటల క్రితం"
    elif seconds < 604800:
        days = int(seconds // 86400)
        return f"{days} రోజుల క్రితం"
    elif seconds < 2592000:
        weeks = int(seconds // 604800)
        return f"{weeks} వారాల క్రితం"
    else:
        return format_telugu_date(date_obj)