"""
Management command to seed initial data.
Usage: python manage.py seed_data
"""

from django.core.management.base import BaseCommand
from categories.models import Category, District
from core.models import SiteSettings


class Command(BaseCommand):
    help = 'Seed initial data: categories, districts, site settings'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('🌱 Starting data seeding...'))

        # Create Site Settings
        SiteSettings.get_settings()
        self.stdout.write(self.style.SUCCESS('✅ Site settings created'))

        # Create Categories
        categories_data = [
            {'name': 'ముఖ్యాంశాలు', 'name_english': 'Top Stories', 'order': 1, 'color': '#dc3545'},
            {'name': 'రాజకీయాలు', 'name_english': 'Politics', 'order': 2, 'color': '#0d6efd'},
            {'name': 'ఆంధ్రప్రదేశ్', 'name_english': 'Andhra Pradesh', 'order': 3, 'color': '#198754'},
            {'name': 'తెలంగాణ', 'name_english': 'Telangana', 'order': 4, 'color': '#fd7e14'},
            {'name': 'జాతీయం', 'name_english': 'National', 'order': 5, 'color': '#6f42c1'},
            {'name': 'అంతర్జాతీయం', 'name_english': 'International', 'order': 6, 'color': '#20c997'},
            {'name': 'సినిమా', 'name_english': 'Cinema', 'order': 7, 'color': '#d63384'},
            {'name': 'క్రీడలు', 'name_english': 'Sports', 'order': 8, 'color': '#0dcaf0'},
            {'name': 'ఆరోగ్యం & జీవనశైలి', 'name_english': 'Health and Lifestyle', 'order': 9, 'color': '#198754'},
            {'name': 'భక్తి / ఆధ్యాత్మికం', 'name_english': 'Devotional', 'order': 10, 'color': '#ffc107'},
            {'name': 'వ్యాపారం / ఆర్థికం', 'name_english': 'Business and Finance', 'order': 11, 'color': '#0d6efd'},
            {'name': 'సాంకేతికత', 'name_english': 'Technology', 'order': 12, 'color': '#6610f2'},
            {'name': 'ఉద్యోగాలు & విద్య', 'name_english': 'Jobs and Education', 'order': 13, 'color': '#198754'},
            {'name': 'క్రైమ్', 'name_english': 'Crime', 'order': 14, 'color': '#dc3545'},
        ]

        for cat_data in categories_data:
            cat, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults={
                    'name_english': cat_data['name_english'],
                    'order': cat_data['order'],
                    'color': cat_data['color'],
                    'is_active': True,
                    'show_in_menu': True,
                    'show_on_homepage': True,
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'✅ Created category: {cat.name}'))
            else:
                self.stdout.write(self.style.WARNING(f'⚠️  Category exists: {cat.name}'))

        # Create Andhra Pradesh Districts
        ap_districts = [
            ('అనంతపురం', 'Anantapur'),
            ('చిత్తూరు', 'Chittoor'),
            ('తూర్పు గోదావరి', 'East Godavari'),
            ('గుంటూరు', 'Guntur'),
            ('కడప', 'Kadapa'),
            ('కృష్ణా', 'Krishna'),
            ('కర్నూలు', 'Kurnool'),
            ('నెల్లూరు', 'Nellore'),
            ('ప్రకాశం', 'Prakasam'),
            ('శ్రీకాకుళం', 'Srikakulam'),
            ('విశాఖపట్నం', 'Visakhapatnam'),
            ('విజయనగరం', 'Vizianagaram'),
            ('పశ్చిమ గోదావరి', 'West Godavari'),
        ]

        for telugu, english in ap_districts:
            dist, created = District.objects.get_or_create(
                name=telugu,
                state='AP',
                defaults={'name_english': english, 'is_active': True}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'✅ Created district: {dist.name}'))

        # Create Telangana Districts (Major ones)
        ts_districts = [
            ('హైదరాబాద్', 'Hyderabad'),
            ('రంగారెడ్డి', 'Rangareddy'),
            ('మేడ్చల్', 'Medchal'),
            ('వరంగల్', 'Warangal'),
            ('కరీంనగర్', 'Karimnagar'),
            ('నిజామాబాద్', 'Nizamabad'),
            ('ఖమ్మం', 'Khammam'),
            ('మహబూబ్‌నగర్', 'Mahbubnagar'),
            ('నల్గొండ', 'Nalgonda'),
            ('మెదక్', 'Medak'),
            ('ఆదిలాబాద్', 'Adilabad'),
            ('సంగారెడ్డి', 'Sangareddy'),
        ]

        for telugu, english in ts_districts:
            dist, created = District.objects.get_or_create(
                name=telugu,
                state='TS',
                defaults={'name_english': english, 'is_active': True}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'✅ Created district: {dist.name}'))

        self.stdout.write(self.style.SUCCESS('\n🎉 Data seeding completed successfully!'))