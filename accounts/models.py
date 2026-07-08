"""
Accounts models - Simplified UserProfile.
"""

from django.db import models
from django.contrib.auth.models import User
from core.models import TimeStampedModel
from core.utils import author_image_path


class UserProfile(TimeStampedModel):
    """
    Extends Django's built-in User model.
    All users have admin access (no role differentiation).
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
        verbose_name="User"
    )

    full_name = models.CharField(
        max_length=200,
        verbose_name="Full Name"
    )
    profile_image = models.ImageField(
        upload_to=author_image_path,
        blank=True,
        null=True,
        verbose_name="Profile Image"
    )
    designation = models.CharField(
        max_length=100,
        blank=True,
        default='Admin',
        verbose_name="Designation"
    )
    bio = models.TextField(
        blank=True,
        default='',
        verbose_name="Short Bio"
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        default='',
        verbose_name="Phone Number"
    )

    facebook = models.URLField(blank=True, default='', verbose_name="Facebook Profile")
    twitter = models.URLField(blank=True, default='', verbose_name="Twitter Profile")

    is_active_author = models.BooleanField(
        default=True,
        verbose_name="Show as Author on Site"
    )

    class Meta:
        verbose_name = "User Profile"
        verbose_name_plural = "User Profiles"
        ordering = ['-created_at']

    def __str__(self):
        return self.full_name

    # Keep these properties for template compatibility
    @property
    def role(self):
        return 'admin'

    def get_role_display(self):
        return 'Admin'

    @property
    def is_super_admin(self):
        return True

    @property
    def is_editor(self):
        return True

    @property
    def is_reporter(self):
        return True

    @property
    def article_count(self):
        return self.user.articles.filter(status='published').count()


class ActivityLog(TimeStampedModel):
    """Tracks important admin activities."""
    ACTION_CHOICES = (
        ('login', 'Login'),
        ('logout', 'Logout'),
        ('create', 'Create'),
        ('update', 'Update'),
        ('delete', 'Delete'),
        ('publish', 'Publish'),
        ('unpublish', 'Unpublish'),
    )

    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='activities'
    )
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    description = models.CharField(max_length=500)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=500, blank=True, default='')

    class Meta:
        verbose_name = "Activity Log"
        verbose_name_plural = "Activity Logs"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['user', '-created_at']),
        ]

    def __str__(self):
        username = self.user.username if self.user else 'Unknown'
        return f"{username} - {self.get_action_display()}"