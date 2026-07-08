"""
Gallery models - Photo galleries and Video collections.
"""

from django.db import models
from django.urls import reverse
from core.models import TimeStampedModel
from core.utils import generate_unique_slug, gallery_image_path


class PhotoGallery(TimeStampedModel):
    """
    Photo gallery collections.
    Example: 'Tirumala Brahmotsavalu Photos', 'Election Rally Pictures'
    """
    title = models.CharField(
        max_length=300,
        verbose_name="Gallery Title (Telugu)"
    )
    slug = models.SlugField(
        max_length=350,
        unique=True,
        blank=True,
        verbose_name="URL Slug"
    )
    description = models.TextField(
        blank=True,
        default='',
        verbose_name="Description"
    )
    cover_image = models.ImageField(
        upload_to=gallery_image_path,
        verbose_name="Cover Image"
    )
    is_published = models.BooleanField(default=True, verbose_name="Published")
    is_featured = models.BooleanField(default=False, verbose_name="Featured")
    view_count = models.PositiveIntegerField(default=0, verbose_name="Views")

    class Meta:
        verbose_name = "Photo Gallery"
        verbose_name_plural = "Photo Galleries"
        ordering = ['-created_at']
        indexes = [models.Index(fields=['slug'])]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generate_unique_slug(self.title, PhotoGallery)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('gallery:photo_detail', kwargs={'slug': self.slug})

    @property
    def image_count(self):
        return self.images.count()


class GalleryImage(TimeStampedModel):
    """Images belonging to a PhotoGallery."""
    gallery = models.ForeignKey(
        PhotoGallery,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name="Gallery"
    )
    image = models.ImageField(
        upload_to=gallery_image_path,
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
        verbose_name = "Gallery Image"
        verbose_name_plural = "Gallery Images"
        ordering = ['order', 'created_at']

    def __str__(self):
        return f"{self.gallery.title} - Image {self.order}"


class VideoGallery(TimeStampedModel):
    """
    Video collection - YouTube videos.
    """
    title = models.CharField(
        max_length=300,
        verbose_name="Video Title (Telugu)"
    )
    slug = models.SlugField(
        max_length=350,
        unique=True,
        blank=True,
        verbose_name="URL Slug"
    )
    description = models.TextField(
        blank=True,
        default='',
        verbose_name="Description"
    )
    video_url = models.URLField(
        verbose_name="YouTube Video URL"
    )
    thumbnail = models.ImageField(
        upload_to=gallery_image_path,
        blank=True,
        null=True,
        verbose_name="Custom Thumbnail (Optional)"
    )
    is_published = models.BooleanField(default=True, verbose_name="Published")
    is_featured = models.BooleanField(default=False, verbose_name="Featured")
    view_count = models.PositiveIntegerField(default=0, verbose_name="Views")

    class Meta:
        verbose_name = "Video"
        verbose_name_plural = "Videos"
        ordering = ['-created_at']
        indexes = [models.Index(fields=['slug'])]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generate_unique_slug(self.title, VideoGallery)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('gallery:video_detail', kwargs={'slug': self.slug})

    @property
    def youtube_id(self):
        """Extract YouTube video ID from URL."""
        import re
        patterns = [
            r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([^&\n?#]+)',
        ]
        for pattern in patterns:
            match = re.search(pattern, self.video_url)
            if match:
                return match.group(1)
        return ''

    @property
    def youtube_embed_url(self):
        """Get YouTube embed URL."""
        if self.youtube_id:
            return f"https://www.youtube.com/embed/{self.youtube_id}"
        return ''

    @property
    def youtube_thumbnail(self):
        """Get YouTube thumbnail URL."""
        if self.thumbnail:
            return self.thumbnail.url
        if self.youtube_id:
            return f"https://img.youtube.com/vi/{self.youtube_id}/hqdefault.jpg"
        return ''