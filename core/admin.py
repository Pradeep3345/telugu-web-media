from django.contrib import admin
from .models import SiteSettings


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ('Basic Info', {
            'fields': ('site_name', 'site_tagline', 'site_logo', 'site_favicon')
        }),
        ('SEO Defaults', {
            'fields': ('meta_description', 'meta_keywords')
        }),
        ('Contact Info', {
            'fields': ('contact_email', 'contact_phone', 'contact_address')
        }),
        ('Social Media', {
            'fields': ('facebook_url', 'twitter_url', 'youtube_url',
                       'instagram_url', 'whatsapp_number', 'telegram_url')
        }),
        ('Footer & Copyright', {
            'fields': ('footer_about', 'copyright_text')
        }),
        ('Analytics & Settings', {
            'fields': ('google_analytics_id', 'maintenance_mode')
        }),
    )

    def has_add_permission(self, request):
        # Prevent adding more than one settings
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False