"""
Custom image template tags for optimization.
"""

from django import template
from django.template.loader import render_to_string

register = template.Library()


@register.simple_tag
def lazy_image(image_url, alt_text='', css_class='', width=None, height=None):
    """
    Render an optimized lazy-loaded image.
    Usage: {% lazy_image image.url "Alt text" "css-class" 300 200 %}
    """
    if not image_url:
        return ''

    attrs = [
        f'src="{image_url}"',
        f'alt="{alt_text}"',
        'loading="lazy"',
        'decoding="async"',
    ]

    if css_class:
        attrs.append(f'class="{css_class}"')
    if width:
        attrs.append(f'width="{width}"')
    if height:
        attrs.append(f'height="{height}"')

    return f'<img {" ".join(attrs)}>'


@register.filter
def add_loading_lazy(html_content):
    """
    Add loading="lazy" to all images in HTML content.
    Useful for CKEditor content.
    """
    import re
    return re.sub(
        r'<img(?![^>]*loading=)',
        '<img loading="lazy" decoding="async"',
        html_content
    )