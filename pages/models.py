"""
Pages models - Static pages, contact messages, newsletter subscribers.
"""

from django.db import models
from django.urls import reverse
from django_ckeditor_5.fields import CKEditor5Field
from core.models import TimeStampedModel
from core.utils import generate_unique_slug


class StaticPage(TimeStampedModel):
    """
    Static pages like About Us, Privacy Policy, Terms & Conditions, etc.
    """
    title = models.CharField(
        max_length=200,
        verbose_name="Page Title"
    )
    slug = models.SlugField(
        max_length=250,
        unique=True,
        blank=True,
        verbose_name="URL Slug"
    )
    content = CKEditor5Field(
        config_name='default',
        verbose_name="Content"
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

    # Display
    show_in_footer = models.BooleanField(
        default=True,
        verbose_name="Show in Footer"
    )
    order = models.PositiveIntegerField(default=0, verbose_name="Order")
    is_published = models.BooleanField(default=True, verbose_name="Published")

    class Meta:
        verbose_name = "Static Page"
        verbose_name_plural = "Static Pages"
        ordering = ['order', 'title']
        indexes = [models.Index(fields=['slug'])]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generate_unique_slug(self.title, StaticPage)
        if not self.meta_title:
            self.meta_title = self.title
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('pages:page_detail', kwargs={'slug': self.slug})


class ContactMessage(TimeStampedModel):
    """
    Messages submitted through the contact form.
    """
    name = models.CharField(
        max_length=200,
        verbose_name="Name"
    )
    email = models.EmailField(verbose_name="Email")
    phone = models.CharField(
        max_length=20,
        blank=True,
        default='',
        verbose_name="Phone"
    )
    subject = models.CharField(
        max_length=300,
        verbose_name="Subject"
    )
    message = models.TextField(verbose_name="Message")

    # Status
    is_read = models.BooleanField(default=False, verbose_name="Read")
    is_replied = models.BooleanField(default=False, verbose_name="Replied")
    admin_notes = models.TextField(
        blank=True,
        default='',
        verbose_name="Admin Notes (Internal)"
    )

    class Meta:
        verbose_name = "Contact Message"
        verbose_name_plural = "Contact Messages"
        ordering = ['-created_at']
        indexes = [models.Index(fields=['-created_at', 'is_read'])]

    def __str__(self):
        return f"{self.name} - {self.subject}"


class NewsletterSubscriber(TimeStampedModel):
    """
    Email newsletter subscribers.
    """
    email = models.EmailField(unique=True, verbose_name="Email")
    name = models.CharField(
        max_length=200,
        blank=True,
        default='',
        verbose_name="Name"
    )
    is_active = models.BooleanField(default=True, verbose_name="Active")

    class Meta:
        verbose_name = "Newsletter Subscriber"
        verbose_name_plural = "Newsletter Subscribers"
        ordering = ['-created_at']

    def __str__(self):
        return self.email