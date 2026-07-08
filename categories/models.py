"""
Categories models - Manages news categories, subcategories, and districts.
"""

from django.db import models
from django.urls import reverse
from core.models import TimeStampedModel
from core.utils import generate_unique_slug


class Category(TimeStampedModel):
    """
    Main news categories.
    Examples: ముఖ్యాంశాలు, రాజకీయాలు, సినిమా, క్రీడలు, etc.
    """
    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Category Name (Telugu)"
    )
    name_english = models.CharField(
        max_length=100,
        verbose_name="Category Name (English - for URL)"
    )
    slug = models.SlugField(
        max_length=120,
        unique=True,
        blank=True,
        verbose_name="URL Slug"
    )
    description = models.TextField(
        blank=True,
        default='',
        verbose_name="Description"
    )
    icon = models.CharField(
        max_length=50,
        blank=True,
        default='',
        help_text="Font Awesome icon class (e.g., fa-newspaper)",
        verbose_name="Icon Class"
    )
    color = models.CharField(
        max_length=20,
        default='#dc3545',
        help_text="Hex color code for category theme",
        verbose_name="Theme Color"
    )
    image = models.ImageField(
        upload_to='categories/',
        blank=True,
        null=True,
        verbose_name="Category Image"
    )

    # Display Settings
    show_in_menu = models.BooleanField(
        default=True,
        verbose_name="Show in Main Menu"
    )
    show_on_homepage = models.BooleanField(
        default=True,
        verbose_name="Show on Homepage"
    )
    order = models.PositiveIntegerField(
        default=0,
        verbose_name="Display Order (lower = first)"
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name="Active"
    )

    # SEO
    meta_title = models.CharField(
        max_length=200,
        blank=True,
        default='',
        verbose_name="Meta Title"
    )
    meta_description = models.TextField(
        max_length=300,
        blank=True,
        default='',
        verbose_name="Meta Description"
    )

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"
        ordering = ['order', 'name']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['is_active', 'order']),
        ]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generate_unique_slug(self.name_english or self.name, Category)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('news:category', kwargs={'slug': self.slug})

    @property
    def article_count(self):
        """Returns count of published articles in this category."""
        return self.articles.filter(status='published').count()


class SubCategory(TimeStampedModel):
    """
    Sub-categories under main categories.
    Example: Under 'క్రీడలు' → 'క్రికెట్', 'ఫుట్‌బాల్', etc.
    """
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='subcategories',
        verbose_name="Parent Category"
    )
    name = models.CharField(
        max_length=100,
        verbose_name="Sub-Category Name (Telugu)"
    )
    name_english = models.CharField(
        max_length=100,
        verbose_name="Sub-Category Name (English)"
    )
    slug = models.SlugField(
        max_length=120,
        unique=True,
        blank=True,
        verbose_name="URL Slug"
    )
    order = models.PositiveIntegerField(default=0, verbose_name="Order")
    is_active = models.BooleanField(default=True, verbose_name="Active")

    class Meta:
        verbose_name = "Sub-Category"
        verbose_name_plural = "Sub-Categories"
        ordering = ['category', 'order', 'name']
        unique_together = [['category', 'name']]
        indexes = [models.Index(fields=['slug'])]

    def __str__(self):
        return f"{self.category.name} → {self.name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generate_unique_slug(self.name_english or self.name, SubCategory)
        super().save(*args, **kwargs)


class District(TimeStampedModel):
    """
    Districts of Andhra Pradesh and Telangana.
    For district-wise news filtering.
    """
    STATE_CHOICES = (
        ('AP', 'Andhra Pradesh'),
        ('TS', 'Telangana'),
    )

    name = models.CharField(
        max_length=100,
        verbose_name="District Name (Telugu)"
    )
    name_english = models.CharField(
        max_length=100,
        verbose_name="District Name (English)"
    )
    slug = models.SlugField(
        max_length=120,
        unique=True,
        blank=True,
        verbose_name="URL Slug"
    )
    state = models.CharField(
        max_length=2,
        choices=STATE_CHOICES,
        verbose_name="State"
    )
    is_active = models.BooleanField(default=True, verbose_name="Active")

    class Meta:
        verbose_name = "District"
        verbose_name_plural = "Districts"
        ordering = ['state', 'name']
        unique_together = [['name', 'state']]
        indexes = [models.Index(fields=['slug'])]

    def __str__(self):
        return f"{self.name} ({self.get_state_display()})"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generate_unique_slug(self.name_english, District)
        super().save(*args, **kwargs)