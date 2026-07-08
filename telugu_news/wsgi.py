"""
WSGI config for Telugu Web Media project.
"""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'telugu_news.settings')
application = get_wsgi_application()