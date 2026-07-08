"""
Utility functions used across the project.
"""

import os
import uuid
from datetime import datetime
from django.utils.text import slugify as django_slugify
from slugify import slugify as python_slugify


def generate_unique_slug(text, model_class, slug_field='slug'):
    """
    Generate a unique slug for any model.
    Handles Telugu text by allowing Unicode characters.
    """
    text = str(text).strip()

    # Check if text contains Telugu characters
    has_telugu = any('\u0C00' <= char <= '\u0C7F' for char in text)

    if has_telugu:
        # For Telugu text: keep Telugu chars + replace spaces/special chars with hyphens
        import re
        # Allow Telugu characters, alphanumeric, and convert everything else to hyphen
        base_slug = re.sub(r'[^\w\u0C00-\u0C7F]+', '-', text, flags=re.UNICODE)
        # Remove leading/trailing hyphens
        base_slug = base_slug.strip('-').lower()
        # Limit length
        base_slug = base_slug[:200]

        if not base_slug:
            base_slug = f"article-{uuid.uuid4().hex[:8]}"
    else:
        # English text - use Django's standard slugify
        base_slug = django_slugify(text)
        if not base_slug:
            base_slug = f"article-{uuid.uuid4().hex[:8]}"

    slug = base_slug
    counter = 1

    # Check if slug exists, if so add counter
    while model_class.objects.filter(**{slug_field: slug}).exists():
        slug = f"{base_slug}-{counter}"
        counter += 1

    return slug


def get_upload_path(instance, filename, folder='articles'):
    """
    Generate organized upload path.
    Example: articles/2024/01/15/unique_filename.jpg
    """
    ext = filename.split('.')[-1].lower()
    unique_name = f"{uuid.uuid4().hex[:12]}.{ext}"
    date_path = datetime.now().strftime('%Y/%m/%d')
    return os.path.join(folder, date_path, unique_name)


def article_image_path(instance, filename):
    """Upload path for article images."""
    return get_upload_path(instance, filename, 'articles')


def advertisement_image_path(instance, filename):
    """Upload path for advertisement images."""
    return get_upload_path(instance, filename, 'advertisements')


def author_image_path(instance, filename):
    """Upload path for author profile images."""
    return get_upload_path(instance, filename, 'authors')


def gallery_image_path(instance, filename):
    """Upload path for gallery images."""
    return get_upload_path(instance, filename, 'gallery')


def truncate_text(text, max_length=150):
    """Truncate text to specified length with ellipsis."""
    if len(text) <= max_length:
        return text
    return text[:max_length].rsplit(' ', 1)[0] + '...'


def format_telugu_date(date_obj):
    """
    Format date in Telugu style.
    Example: 15 జనవరి 2024
    """
    telugu_months = {
        1: 'జనవరి', 2: 'ఫిబ్రవరి', 3: 'మార్చి',
        4: 'ఏప్రిల్', 5: 'మే', 6: 'జూన్',
        7: 'జూలై', 8: 'ఆగస్టు', 9: 'సెప్టెంబర్',
        10: 'అక్టోబర్', 11: 'నవంబర్', 12: 'డిసెంబర్'
    }

    telugu_days = {
        'Monday': 'సోమవారం',
        'Tuesday': 'మంగళవారం',
        'Wednesday': 'బుధవారం',
        'Thursday': 'గురువారం',
        'Friday': 'శుక్రవారం',
        'Saturday': 'శనివారం',
        'Sunday': 'ఆదివారం',
    }

    day_name = telugu_days.get(date_obj.strftime('%A'), '')
    month_name = telugu_months.get(date_obj.month, '')

    return f"{day_name}, {date_obj.day} {month_name} {date_obj.year}"