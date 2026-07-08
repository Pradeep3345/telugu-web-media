"""
Show database statistics.
Usage: python manage.py db_stats
"""

from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = 'Show database statistics'

    def handle(self, *args, **kwargs):
        from news.models import Article, BreakingNews, ArticleView
        from categories.models import Category, SubCategory, District
        from advertisements.models import Advertisement
        from gallery.models import PhotoGallery, VideoGallery, GalleryImage
        from pages.models import ContactMessage, NewsletterSubscriber, StaticPage
        from django.contrib.auth.models import User

        self.stdout.write(self.style.SUCCESS('\n📊 DATABASE STATISTICS\n'))

        stats = [
            ('Users', User.objects.count()),
            ('Articles', Article.objects.count()),
            ('Published Articles', Article.objects.filter(status='published').count()),
            ('Article Views Logged', ArticleView.objects.count()),
            ('Breaking News', BreakingNews.objects.count()),
            ('Categories', Category.objects.count()),
            ('Sub-Categories', SubCategory.objects.count()),
            ('Districts', District.objects.count()),
            ('Advertisements', Advertisement.objects.count()),
            ('Photo Galleries', PhotoGallery.objects.count()),
            ('Gallery Images', GalleryImage.objects.count()),
            ('Videos', VideoGallery.objects.count()),
            ('Contact Messages', ContactMessage.objects.count()),
            ('Newsletter Subscribers', NewsletterSubscriber.objects.count()),
            ('Static Pages', StaticPage.objects.count()),
        ]

        for label, count in stats:
            self.stdout.write(f'  {label:.<30} {count:>10}')

        # Database size info
        self.stdout.write(self.style.SUCCESS('\n💾 STORAGE\n'))

        with connection.cursor() as cursor:
            try:
                cursor.execute("SELECT page_count * page_size as size FROM pragma_page_count(), pragma_page_size()")
                size_bytes = cursor.fetchone()[0]
                size_mb = size_bytes / (1024 * 1024)
                self.stdout.write(f'  Database size: {size_mb:.2f} MB')
            except Exception:
                self.stdout.write('  Database size: N/A (not SQLite)')

        self.stdout.write(self.style.SUCCESS('\n✅ Done!\n'))