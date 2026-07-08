"""
Advertisement management forms.
"""

from django import forms
from django.utils import timezone
from .models import Advertisement


class AdvertisementForm(forms.ModelForm):
    """Form for creating/editing advertisements."""

    class Meta:
        model = Advertisement
        fields = [
            'title', 'advertiser_name', 'ad_type',
            'image', 'html_code', 'target_url', 'alt_text',
            'position', 'order',
            'start_date', 'end_date',
            'is_active', 'open_in_new_tab',
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Internal title (e.g., Diwali Sale Banner)',
            }),
            'advertiser_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Company / Advertiser name',
            }),
            'ad_type': forms.Select(attrs={
                'class': 'form-select',
                'id': 'id_ad_type',
            }),
            'image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
                'id': 'id_image',
            }),
            'html_code': forms.Textarea(attrs={
                'class': 'form-control font-monospace',
                'rows': 8,
                'placeholder': '<!-- Paste your ad code (AdSense, custom HTML, etc.) -->',
                'id': 'id_html_code',
            }),
            'target_url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://example.com',
            }),
            'alt_text': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Alt text for SEO/accessibility',
            }),
            'position': forms.Select(attrs={
                'class': 'form-select',
                'id': 'id_position',
            }),
            'order': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
            }),
            'start_date': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local',
            }),
            'end_date': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local',
            }),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'open_in_new_tab': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # End date is optional
        self.fields['end_date'].required = False
        self.fields['advertiser_name'].required = False
        self.fields['target_url'].required = False

        # If editing and image exists, image is not required
        if self.instance and self.instance.pk and self.instance.image:
            self.fields['image'].required = False

        # Set default start date for new ads
        if not self.instance.pk:
            self.fields['start_date'].initial = timezone.now()

        # Format datetime for HTML5 datetime-local input
        for field_name in ['start_date', 'end_date']:
            if self.instance and getattr(self.instance, field_name):
                value = getattr(self.instance, field_name)
                self.initial[field_name] = value.strftime('%Y-%m-%dT%H:%M')

    def clean(self):
        cleaned_data = super().clean()
        ad_type = cleaned_data.get('ad_type')
        image = cleaned_data.get('image')
        html_code = cleaned_data.get('html_code', '').strip()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')

        # Validate based on ad type
        if ad_type == 'image':
            # For image ads, image is required (unless already exists)
            if not image and not (self.instance.pk and self.instance.image):
                raise forms.ValidationError({
                    'image': "Image is required for Image Banner ads."
                })
        elif ad_type == 'html':
            # For HTML ads, html_code is required
            if not html_code:
                raise forms.ValidationError({
                    'html_code': "HTML code is required for HTML/Script ads."
                })

        # Date validation
        if start_date and end_date and end_date <= start_date:
            raise forms.ValidationError({
                'end_date': "End date must be after start date."
            })

        return cleaned_data