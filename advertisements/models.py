"""
Advertisements models - Banner ads management for the site.
"""

from django.db import models
from django.utils import timezone
from core.models import TimeStampedModel
from core.utils import advertisement_image_path


class Advertisement(TimeStampedModel):
    """
    Advertisement banners for various positions on the site.
    Admin can upload ad images, set positions, and track clicks/impressions.
    """
    POSITION_CHOICES = (
        ('header', 'Header Top Banner'),
        ('header_below', 'Below Header Banner'),
        ('homepage_top', 'Homepage Top'),
        ('homepage_middle', 'Homepage Middle'),
        ('homepage_bottom', 'Homepage Bottom'),
        ('sidebar', 'Sidebar (Right)'),
        ('sidebar_bottom', 'Sidebar Bottom'),
        ('between_articles', 'Between Articles'),
        ('article_top', 'Article Page Top'),
        ('article_bottom', 'Article Page Bottom'),
        ('article_sidebar', 'Article Page Sidebar'),
        ('category_top', 'Category Page Top'),
        ('footer', 'Footer Banner'),
        ('popup', 'Popup Ad'),
        ('ticker', 'Ticker/Marquee Area'),
    )

    AD_TYPE_CHOICES = (
        ('image', 'Image Banner'),
        ('html', 'HTML/Script Code (Google AdSense, etc.)'),
    )

    # Basic Info
    title = models.CharField(
        max_length=200,
        verbose_name="Advertisement Title (for internal reference)"
    )
    advertiser_name = models.CharField(
        max_length=200,
        blank=True,
        default='',
        verbose_name="Advertiser Name"
    )

    # Ad Content
    ad_type = models.CharField(
        max_length=20,
        choices=AD_TYPE_CHOICES,
        default='image',
        verbose_name="Ad Type"
    )
    image = models.ImageField(
        upload_to=advertisement_image_path,
        blank=True,
        null=True,
        verbose_name="Ad Image (Banner)",
        help_text="Upload banner image based on position size"
    )
    html_code = models.TextField(
        blank=True,
        default='',
        verbose_name="HTML/Script Code",
        help_text="Paste Google AdSense or other ad network code here"
    )
    target_url = models.URLField(
        blank=True,
        default='',
        verbose_name="Click URL",
        help_text="Where users will be redirected on click"
    )
    alt_text = models.CharField(
        max_length=200,
        blank=True,
        default='Advertisement',
        verbose_name="Alt Text (for SEO/accessibility)"
    )

    # Placement
    position = models.CharField(
        max_length=30,
        choices=POSITION_CHOICES,
        verbose_name="Ad Position"
    )
    order = models.PositiveIntegerField(
        default=0,
        verbose_name="Display Order (lower = first)"
    )

    # Scheduling
    start_date = models.DateTimeField(
        default=timezone.now,
        verbose_name="Start Date & Time"
    )
    end_date = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="End Date & Time",
        help_text="Leave blank for permanent ad"
    )

    # Status
    is_active = models.BooleanField(
        default=True,
        verbose_name="Active"
    )
    open_in_new_tab = models.BooleanField(
        default=True,
        verbose_name="Open Link in New Tab"
    )

    # Tracking
    impression_count = models.PositiveIntegerField(
        default=0,
        verbose_name="Impressions (Views)"
    )
    click_count = models.PositiveIntegerField(
        default=0,
        verbose_name="Clicks"
    )

    class Meta:
        verbose_name = "Advertisement"
        verbose_name_plural = "Advertisements"
        ordering = ['position', 'order']
        indexes = [
            models.Index(fields=['position', 'is_active']),
            models.Index(fields=['is_active', 'start_date', 'end_date']),
        ]

    def __str__(self):
        return f"{self.title} ({self.get_position_display()})"

    @property
    def is_expired(self):
        """Check if ad has expired."""
        if self.end_date:
            return timezone.now() > self.end_date
        return False

    @property
    def is_running(self):
        """Check if ad is currently active and running."""
        now = timezone.now()
        if not self.is_active:
            return False
        if self.start_date > now:
            return False
        if self.end_date and self.end_date < now:
            return False
        return True

    @property
    def ctr(self):
        """Click-Through Rate (%)."""
        if self.impression_count == 0:
            return 0
        return round((self.click_count / self.impression_count) * 100, 2)

    def increment_impression(self):
        """Increment impression count."""
        self.impression_count = models.F('impression_count') + 1
        self.save(update_fields=['impression_count'])

    def increment_click(self):
        """Increment click count."""
        self.click_count = models.F('click_count') + 1
        self.save(update_fields=['click_count'])