"""
Gallery forms.
"""

from django import forms
from .models import PhotoGallery, GalleryImage, VideoGallery


class PhotoGalleryForm(forms.ModelForm):
    """Form for creating/editing photo galleries."""

    class Meta:
        model = PhotoGallery
        fields = ['title', 'description', 'cover_image', 'is_published', 'is_featured']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Gallery title in Telugu...',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Brief description...',
            }),
            'cover_image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            }),
            'is_published': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_featured': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class VideoGalleryForm(forms.ModelForm):
    """Form for creating/editing videos."""

    class Meta:
        model = VideoGallery
        fields = ['title', 'description', 'video_url', 'thumbnail',
                  'is_published', 'is_featured']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Video title in Telugu...',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Video description...',
            }),
            'video_url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://youtube.com/watch?v=...',
            }),
            'thumbnail': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            }),
            'is_published': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_featured': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }