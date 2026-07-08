"""
Cache warmup command - pre-loads cache after deployment.
Usage: python manage.py warmup_cache
"""

from django.core.management.base import BaseCommand
from django.test import Client
from django.core.cache import cache


class Command(BaseCommand):
    help = 'Warm up the cache by visiting key pages'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('🔥 Warming up cache...'))

        # Clear existing cache first
        cache.clear()
        self.stdout.write('Cache cleared.')

        client = Client()

        # Pages to warm up
        urls = [
            '/',
            '/articles/',
            '/feed/',
            '/sitemap.xml',
        ]

        # Add category pages
        from categories.models import Category
        for cat in Category.objects.filter(is_active=True):
            urls.append(f'/category/{cat.slug}/')

        for url in urls:
            try:
                response = client.get(url)
                status = '✅' if response.status_code == 200 else '⚠️'
                self.stdout.write(f'{status} {url} → {response.status_code}')
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'❌ {url} → {e}'))

        self.stdout.write(self.style.SUCCESS('\n🎉 Cache warmed up!'))