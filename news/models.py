"""
News models - Articles, Tags, Breaking News, and View tracking.
"""

from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from django_ckeditor_5.fields import CKEditor5Field
from core.models import TimeStampedModel
from core.utils import generate_unique_slug, article_image_path
from categories.models import Category, SubCategory, District


class Tag(TimeStampedModel):
    """
    Tags for articles - helps with SEO and related content.
    Example: 'Modi', 'Cricket', 'Tollywood', etc.
    """
    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Tag Name"
    )
    slug = models.SlugField(
        max_length=120,
        unique=True,
        blank=True,
        verbose_name="URL Slug"
    )

    class Meta:
        verbose_name = "Tag"
        verbose_name_plural = "Tags"
        ordering = ['name']
        indexes = [models.Index(fields=['slug'])]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generate_unique_slug(self.name, Tag)
        super().save(*args, **kwargs)


class Article(TimeStampedModel):
    """
    Main News Article model - This is the heart of our news website.
    """
    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('scheduled', 'Scheduled'),
        ('archived', 'Archived'),
    )

    # Basic Info
    title = models.CharField(
        max_length=300,
        verbose_name="Article Title (Telugu)"
    )
    slug = models.SlugField(
        max_length=350,
        unique=True,
        blank=True,
        verbose_name="URL Slug"
    )
    short_description = models.TextField(
        max_length=500,
        verbose_name="Short Description / Summary",
        help_text="Brief summary shown in listings (max 500 characters)"
    )
    content = CKEditor5Field(
        config_name='default',
        verbose_name="Article Content"
    )

    # Categorization
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='articles',
        verbose_name="Category"
    )
    subcategory = models.ForeignKey(
        SubCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='articles',
        verbose_name="Sub-Category"
    )
    district = models.ForeignKey(
        District,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='articles',
        verbose_name="District (Optional)"
    )
    tags = models.ManyToManyField(
        Tag,
        blank=True,
        related_name='articles',
        verbose_name="Tags"
    )

    # Author
    author = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='articles',
        verbose_name="Author/Reporter"
    )

    # Images
    featured_image = models.ImageField(
        upload_to=article_image_path,
        verbose_name="Featured Image",
        help_text="Main image shown at top (Recommended: 1200x675px)"
    )
    featured_image_caption = models.CharField(
        max_length=300,
        blank=True,
        default='',
        verbose_name="Image Caption"
    )

    # Video (Optional)
    video_url = models.URLField(
        blank=True,
        default='',
        verbose_name="Video URL (YouTube)",
        help_text="YouTube video URL for video news"
    )

    # Publishing
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft',
        verbose_name="Status"
    )
    published_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Publish Date & Time",
        help_text="Leave blank to publish immediately. Set future date to schedule."
    )

    # Flags
    is_featured = models.BooleanField(
        default=False,
        verbose_name="Featured Article",
        help_text="Show in featured section on homepage"
    )
    is_breaking = models.BooleanField(
        default=False,
        verbose_name="Breaking News",
        help_text="Show in breaking news ticker"
    )
    is_trending = models.BooleanField(
        default=False,
        verbose_name="Trending Article",
        help_text="Mark as trending"
    )
    allow_comments = models.BooleanField(
        default=False,
        verbose_name="Allow Comments"
    )

    # SEO
    meta_title = models.CharField(
        max_length=200,
        blank=True,
        default='',
        verbose_name="Meta Title (SEO)",
        help_text="Leave blank to use article title"
    )
    meta_description = models.TextField(
        max_length=300,
        blank=True,
        default='',
        verbose_name="Meta Description (SEO)",
        help_text="Leave blank to use short description"
    )
    meta_keywords = models.CharField(
        max_length=500,
        blank=True,
        default='',
        verbose_name="Meta Keywords (SEO)"
    )

    # Statistics
    view_count = models.PositiveIntegerField(
        default=0,
        verbose_name="View Count"
    )

    class Meta:
        verbose_name = "Article"
        verbose_name_plural = "Articles"
        ordering = ['-published_at', '-created_at']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['-published_at']),
            models.Index(fields=['status', '-published_at']),
            models.Index(fields=['category', 'status']),
            models.Index(fields=['is_featured', 'status']),
            models.Index(fields=['is_breaking', 'status']),
            models.Index(fields=['is_trending', 'status']),
            models.Index(fields=['-view_count']),  # For "most viewed"
            models.Index(fields=['author', 'status']),  # For author pages
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        # Auto-generate slug
        if not self.slug:
            self.slug = generate_unique_slug(self.title, Article)

        # Auto-set published_at when status changes to published
        if self.status == 'published' and not self.published_at:
            self.published_at = timezone.now()

        # Auto-fill SEO fields if empty
        if not self.meta_title:
            self.meta_title = self.title[:200]
        if not self.meta_description:
            self.meta_description = self.short_description[:300]

        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('news:article_detail', kwargs={'slug': self.slug})

    @property
    def is_published(self):
        """Check if article is published and publish date has passed."""
        if self.status != 'published':
            return False
        if self.published_at and self.published_at > timezone.now():
            return False
        return True

    @property
    def reading_time(self):
        """Calculate reading time in minutes."""
        word_count = len(self.content.split())
        minutes = max(1, round(word_count / 200))
        return minutes

    def increment_view_count(self):
        """Increment view count (called when article is viewed)."""
        self.view_count = models.F('view_count') + 1
        self.save(update_fields=['view_count'])


class ArticleImage(TimeStampedModel):
    """
    Additional images for an article (gallery).
    An article can have multiple images apart from the featured image.
    """
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name='gallery_images',
        verbose_name="Article"
    )
    image = models.ImageField(
        upload_to=article_image_path,
        verbose_name="Image"
    )
    caption = models.CharField(
        max_length=300,
        blank=True,
        default='',
        verbose_name="Caption"
    )
    order = models.PositiveIntegerField(default=0, verbose_name="Order")

    class Meta:
        verbose_name = "Article Image"
        verbose_name_plural = "Article Images"
        ordering = ['order', 'created_at']

    def __str__(self):
        return f"{self.article.title} - Image {self.order}"


class BreakingNews(TimeStampedModel):
    """
    Quick breaking news entries for the ticker/marquee at top.
    These are short text-only news items.
    """
    text = models.CharField(
        max_length=500,
        verbose_name="Breaking News Text"
    )
    link = models.URLField(
        blank=True,
        default='',
        verbose_name="Link (Optional)",
        help_text="External or internal URL to click"
    )
    article = models.ForeignKey(
        Article,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='breaking_entries',
        verbose_name="Related Article (Optional)"
    )
    is_active = models.BooleanField(default=True, verbose_name="Active")
    order = models.PositiveIntegerField(default=0, verbose_name="Order")
    expires_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Expires At",
        help_text="Auto-deactivate after this date"
    )

    class Meta:
        verbose_name = "Breaking News"
        verbose_name_plural = "Breaking News"
        ordering = ['order', '-created_at']

    def __str__(self):
        return self.text[:80]

    @property
    def is_expired(self):
        if self.expires_at:
            return timezone.now() > self.expires_at
        return False


class ArticleView(TimeStampedModel):
    """
    Track individual article views for analytics.
    Helps determine trending/most-read articles.
    """
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name='views',
        verbose_name="Article"
    )
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        verbose_name="IP Address"
    )
    user_agent = models.CharField(
        max_length=500,
        blank=True,
        default='',
        verbose_name="User Agent"
    )
    referrer = models.URLField(
        blank=True,
        default='',
        verbose_name="Referrer URL"
    )

    class Meta:
        verbose_name = "Article View"
        verbose_name_plural = "Article Views"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['article', '-created_at']),
            models.Index(fields=['-created_at']),
        ]

    def __str__(self):
        return f"{self.article.title[:50]} - {self.created_at}"