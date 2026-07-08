"""
Category, SubCategory, District forms.
"""

from django import forms
from .models import Category, SubCategory, District


class CategoryForm(forms.ModelForm):
    """Form for creating/editing categories."""

    class Meta:
        model = Category
        fields = [
            'name', 'name_english', 'description',
            'icon', 'color', 'image',
            'show_in_menu', 'show_on_homepage', 'order', 'is_active',
            'meta_title', 'meta_description',
        ]
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'రాజకీయాలు',
            }),
            'name_english': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Politics',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Brief description of this category...',
            }),
            'icon': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'fa-newspaper',
                'id': 'id_icon',
            }),
            'color': forms.TextInput(attrs={
                'class': 'form-control form-control-color',
                'type': 'color',
                'id': 'id_color',
            }),
            'image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            }),
            'show_in_menu': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'show_on_homepage': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'order': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
            }),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'meta_title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'SEO Title (optional)',
            }),
            'meta_description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'SEO Description (optional)',
            }),
        }


class SubCategoryForm(forms.ModelForm):
    """Form for creating/editing sub-categories."""

    class Meta:
        model = SubCategory
        fields = ['category', 'name', 'name_english', 'order', 'is_active']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'క్రికెట్',
            }),
            'name_english': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Cricket',
            }),
            'order': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
            }),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = Category.objects.filter(
            is_active=True
        ).order_by('order', 'name')


class DistrictForm(forms.ModelForm):
    """Form for creating/editing districts."""

    class Meta:
        model = District
        fields = ['name', 'name_english', 'state', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'హైదరాబాద్',
            }),
            'name_english': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Hyderabad',
            }),
            'state': forms.Select(attrs={'class': 'form-select'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }