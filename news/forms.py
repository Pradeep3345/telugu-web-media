"""
Article management forms.
"""

from django import forms
from django_ckeditor_5.widgets import CKEditor5Widget
from .models import Article, Tag, BreakingNews
from categories.models import Category, SubCategory


class ArticleForm(forms.ModelForm):
    """Form for creating/editing articles."""

    # Custom field for tags (comma-separated input)
    tags_input = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter tags separated by commas (e.g., Modi, Cricket, Telugu)',
            'data-role': 'tagsinput',
        }),
        help_text="Separate tags with commas. New tags will be created automatically.",
        label='Tags'
    )

    class Meta:
        model = Article
        fields = [
            'title', 'short_description', 'content',
            'category', 'subcategory', 'district',
            'featured_image', 'featured_image_caption', 'video_url',
            'status', 'published_at',
            'is_featured', 'is_breaking', 'is_trending', 'allow_comments',
            'meta_title', 'meta_description', 'meta_keywords',
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control form-control-lg',
                'placeholder': 'Enter article title in Telugu...',
            }),
            'short_description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Brief summary of the article (max 500 characters)',
                'maxlength': 500,
            }),
            'content': CKEditor5Widget(
                attrs={'class': 'django_ckeditor_5'},
                config_name='default'
            ),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'subcategory': forms.Select(attrs={'class': 'form-select'}),
            'district': forms.Select(attrs={'class': 'form-select'}),
            'featured_image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            }),
            'featured_image_caption': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Optional caption for featured image',
            }),
            'video_url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://youtube.com/watch?v=...',
            }),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'published_at': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local',
            }),
            'is_featured': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_breaking': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_trending': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'allow_comments': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'meta_title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'SEO Title (leave blank to use article title)',
                'maxlength': 200,
            }),
            'meta_description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'SEO Description (max 300 characters)',
                'maxlength': 300,
            }),
            'meta_keywords': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Keywords separated by commas',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Make subcategory and district optional
        self.fields['subcategory'].required = False
        self.fields['subcategory'].empty_label = "-- Select Sub-Category (Optional) --"

        self.fields['district'].required = False
        self.fields['district'].empty_label = "-- Select District (Optional) --"

        # Make published_at not required (auto-set when publishing)
        self.fields['published_at'].required = False

        # Make featured_image not required on edit
        if self.instance and self.instance.pk and self.instance.featured_image:
            self.fields['featured_image'].required = False

        # If editing existing article, populate tags
        if self.instance and self.instance.pk:
            existing_tags = self.instance.tags.values_list('name', flat=True)
            self.fields['tags_input'].initial = ', '.join(existing_tags)

    def clean_title(self):
        title = self.cleaned_data.get('title', '').strip()
        if len(title) < 10:
            raise forms.ValidationError("Title must be at least 10 characters long.")
        return title

    def clean_short_description(self):
        desc = self.cleaned_data.get('short_description', '').strip()
        if len(desc) < 20:
            raise forms.ValidationError("Short description must be at least 20 characters.")
        return desc

    def save(self, commit=True):
        article = super().save(commit=False)

        if commit:
            article.save()

            # Handle tags
            tags_input = self.cleaned_data.get('tags_input', '')
            if tags_input:
                # Clear existing tags
                article.tags.clear()

                tag_names = [t.strip() for t in tags_input.split(',') if t.strip()]
                for tag_name in tag_names:
                    tag, _ = Tag.objects.get_or_create(name=tag_name)
                    article.tags.add(tag)

            # Save M2M fields
            self.save_m2m()

        return article


class BreakingNewsForm(forms.ModelForm):
    """Form for breaking news ticker entries."""

    class Meta:
        model = BreakingNews
        fields = ['text', 'link', 'article', 'is_active', 'order', 'expires_at']
        widgets = {
            'text': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Breaking news text...',
                'maxlength': 500,
            }),
            'link': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://... (optional)',
            }),
            'article': forms.Select(attrs={'class': 'form-select'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
            'expires_at': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['article'].required = False
        self.fields['article'].empty_label = "-- Link to existing article (Optional) --"
        self.fields['expires_at'].required = False
        self.fields['link'].required = False

        # Only show published articles in dropdown
        from .models import Article
        self.fields['article'].queryset = Article.objects.filter(
            status='published'
        ).order_by('-published_at')


