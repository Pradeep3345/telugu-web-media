"""
Core models - shared across the entire project.
Contains base classes and site-wide settings.
"""

from django.db import models


class TimeStampedModel(models.Model):
    """
    Abstract base model that provides self-updating
    'created_at' and 'updated_at' fields.
    All other models will inherit from this.
    """
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Created At")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Updated At")

    class Meta:
        abstract = True  # This model won't create its own table


class SiteSettings(TimeStampedModel):
    """
    Singleton model for site-wide settings.
    Only ONE instance should exist - controlled in save() method.
    Admin can update site logo, contact info, social links, etc.
    """
    # Basic Site Info
    site_name = models.CharField(
        max_length=200,
        default='తెలుగు Web మీడియా',
        verbose_name="Site Name"
    )
    site_tagline = models.CharField(
        max_length=200,
        default='మన ఊరు • మన వార్త',
        verbose_name="Site Tagline"
    )
    site_logo = models.ImageField(
        upload_to='logos/',
        blank=True,
        null=True,
        verbose_name="Site Logo"
    )
    site_favicon = models.ImageField(
        upload_to='logos/',
        blank=True,
        null=True,
        verbose_name="Favicon (32x32 px)"
    )

    # SEO Defaults
    meta_description = models.TextField(
        max_length=300,
        default='తెలుగు వెబ్ మీడియా - తాజా తెలుగు వార్తలు',
        verbose_name="Default Meta Description"
    )
    meta_keywords = models.CharField(
        max_length=500,
        default='తెలుగు వార్తలు, Telugu News',
        verbose_name="Default Meta Keywords"
    )

    # Contact Information
    contact_email = models.EmailField(
        default='info@teluguwebmedia.com',
        verbose_name="Contact Email"
    )
    contact_phone = models.CharField(
        max_length=20,
        default='+91 9876543210',
        verbose_name="Contact Phone"
    )
    contact_address = models.TextField(
        default='Hyderabad, Telangana, India',
        verbose_name="Contact Address"
    )

    # Social Media Links
    facebook_url = models.URLField(blank=True, default='#', verbose_name="Facebook URL")
    twitter_url = models.URLField(blank=True, default='#', verbose_name="Twitter/X URL")
    youtube_url = models.URLField(blank=True, default='#', verbose_name="YouTube URL")
    instagram_url = models.URLField(blank=True, default='#', verbose_name="Instagram URL")
    whatsapp_number = models.CharField(
        max_length=20,
        blank=True,
        default='',
        verbose_name="WhatsApp Number (with country code)"
    )
    telegram_url = models.URLField(blank=True, default='#', verbose_name="Telegram URL")

    # Footer Info
    footer_about = models.TextField(
        default='తెలుగు వెబ్ మీడియా మీకు తాజా వార్తలను అందిస్తుంది.',
        verbose_name="Footer About Text"
    )
    copyright_text = models.CharField(
        max_length=200,
        default='© 2024 తెలుగు Web మీడియా. All rights reserved.',
        verbose_name="Copyright Text"
    )

    # Analytics
    google_analytics_id = models.CharField(
        max_length=50,
        blank=True,
        default='',
        verbose_name="Google Analytics ID (e.g., GA-XXXXX)"
    )

    # Maintenance Mode
    maintenance_mode = models.BooleanField(
        default=False,
        verbose_name="Maintenance Mode (site will be offline)"
    )

    class Meta:
        verbose_name = "Site Settings"
        verbose_name_plural = "Site Settings"

    def __str__(self):
        return self.site_name

    def save(self, *args, **kwargs):
        """Ensure only ONE settings instance exists (Singleton pattern)."""
        self.pk = 1  # Always use ID = 1
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        """Prevent deletion of settings."""
        pass

    @classmethod
    def get_settings(cls):
        """Get or create the singleton settings instance."""
        obj, created = cls.objects.get_or_create(pk=1)
        return obj