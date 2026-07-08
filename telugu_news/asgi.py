"""
ASGI config for Telugu Web Media project.
"""

import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'telugu_news.settings')
application = get_asgi_application()