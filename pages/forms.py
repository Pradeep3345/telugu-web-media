"""
Pages forms.
"""

from django import forms
from .models import StaticPage, ContactMessage


class StaticPageForm(forms.ModelForm):
    """Form for static pages."""

    class Meta:
        model = StaticPage
        fields = ['title', 'content', 'meta_title', 'meta_description',
                  'show_in_footer', 'order', 'is_published']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'meta_title': forms.TextInput(attrs={'class': 'form-control'}),
            'meta_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'show_in_footer': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
            'is_published': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ContactForm(forms.ModelForm):
    """Public contact form."""

    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'phone', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'మీ పేరు',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'మీ ఇమెయిల్',
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'మీ ఫోన్ నంబర్ (optional)',
            }),
            'subject': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'విషయం',
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'మీ సందేశం...',
            }),
        }