"""
Seed sample articles for testing.
Usage: python manage.py seed_articles
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
import random

from news.models import Article, BreakingNews
from categories.models import Category


class Command(BaseCommand):
    help = 'Seed sample articles for testing'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('🌱 Creating sample articles...'))

        # Get admin user
        user = User.objects.filter(is_superuser=True).first()
        if not user:
            self.stdout.write(self.style.ERROR('No superuser found!'))
            return

        # Sample article titles by category
        sample_articles = {
            'రాజకీయాలు': [
                'ఆంధ్రప్రదేశ్ ముఖ్యమంత్రి కీలక నిర్ణయం',
                'తెలంగాణ అసెంబ్లీ సమావేశాలు ప్రారంభం',
                'మోదీ హైదరాబాద్ పర్యటన ఖరారు',
                'రాహుల్ గాంధీ తెలుగు రాష్ట్రాల పర్యటన',
            ],
            'సినిమా': [
                'మహేష్ బాబు కొత్త సినిమా ప్రకటన',
                'పుష్ప 2 బాక్సాఫీస్ రికార్డులు',
                'రాజమౌళి తదుపరి సినిమా అప్‌డేట్',
                'NTR జూనియర్ కొత్త ప్రాజెక్ట్',
            ],
            'క్రీడలు': [
                'భారత క్రికెట్ జట్టు విజయం',
                'IPL 2025 వేలం ప్రకటన',
                'విరాట్ కోహ్లి శతకం',
                'ఒలంపిక్స్‌లో భారత్‌కు పతకం',
            ],
            'ఆంధ్రప్రదేశ్': [
                'అమరావతి అభివృద్ధి పనులు',
                'తిరుపతి ఆలయ ప్రత్యేక పూజలు',
                'విశాఖపట్నం పోర్ట్ విస్తరణ',
                'రాజమండ్రి కొత్త ప్రాజెక్ట్',
            ],
            'తెలంగాణ': [
                'హైదరాబాద్ మెట్రో రెండో దశ',
                'KCR కీలక ప్రకటన',
                'వరంగల్ స్మార్ట్ సిటీ',
                'కరీంనగర్ అభివృద్ధి పనులు',
            ],
        }

        sample_descriptions = [
            'ఈ వార్త గురించి మరిన్ని వివరాలు త్వరలో వెల్లడించబడతాయి. మరిన్ని అప్‌డేట్ల కోసం వేచి ఉండండి.',
            'ఈ సంఘటనపై అధికారిక ప్రకటన త్వరలో రానుంది. పూర్తి వివరాలు మా న్యూస్ పోర్టల్‌లో చూడవచ్చు.',
            'ముఖ్యమైన వార్త - పూర్తి వివరాల కోసం మా వెబ్‌సైట్‌ని తరచుగా చూస్తుండండి.',
        ]

        sample_content = """
        <p>ఇది ఒక sample article. ఇది testing కోసం create చేయబడింది.</p>
        <p>మీరు actual content తో replace చేయవచ్చు. ఈ article లో image, video, formatting అన్నీ ఉంటాయి.</p>
        <h3>ముఖ్యాంశాలు:</h3>
        <ul>
            <li>మొదటి point</li>
            <li>రెండవ point</li>
            <li>మూడవ point</li>
        </ul>
        <p>మరిన్ని వివరాలు త్వరలో update చేయబడతాయి.</p>
        """

        count = 0
        for cat_name, titles in sample_articles.items():
            try:
                category = Category.objects.get(name=cat_name)
            except Category.DoesNotExist:
                continue

            for i, title in enumerate(titles):
                # Random date in last 7 days
                random_days = random.randint(0, 7)
                random_hours = random.randint(0, 23)
                pub_date = timezone.now() - timedelta(days=random_days, hours=random_hours)

                article, created = Article.objects.get_or_create(
                    title=title,
                    defaults={
                        'short_description': random.choice(sample_descriptions),
                        'content': sample_content,
                        'category': category,
                        'author': user,
                        'status': 'published',
                        'published_at': pub_date,
                        'is_featured': random.choice([True, False, False]),
                        'is_trending': random.choice([True, False, False, False]),
                        'view_count': random.randint(50, 5000),
                    }
                )
                if created:
                    count += 1
                    self.stdout.write(self.style.SUCCESS(f'✅ Created: {title}'))

        # Create some breaking news
        breaking_news_texts = [
            'మోదీ హైదరాబాద్‌లో ప్రజలను ఉద్దేశించి ప్రసంగం',
            'తెలుగు రాష్ట్రాల్లో భారీ వర్షాలు - రెడ్ అలర్ట్',
            'AP అసెంబ్లీలో కీలక బిల్లు ఆమోదం',
            'క్రికెట్ ప్రపంచ కప్‌లో భారత్ సెమీ ఫైనల్‌కి',
        ]

        for idx, text in enumerate(breaking_news_texts):
            BreakingNews.objects.get_or_create(
                text=text,
                defaults={
                    'is_active': True,
                    'order': idx,
                }
            )

        self.stdout.write(self.style.SUCCESS(f'\n🎉 Created {count} articles and breaking news!'))
        self.stdout.write(self.style.SUCCESS('Visit http://127.0.0.1:8000/ to see your news portal!'))