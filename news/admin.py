from django.contrib import admin
from .models import Tag, Article, ArticleImage, BreakingNews, ArticleView


class ArticleImageInline(admin.TabularInline):
    model = ArticleImage
    extra = 1


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    search_fields = ['name']


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'author', 'status',
                    'is_featured', 'is_breaking', 'published_at', 'view_count']
    list_filter = ['status', 'category', 'is_featured', 'is_breaking',
                   'is_trending', 'published_at']
    search_fields = ['title', 'short_description', 'content']
    list_editable = ['status', 'is_featured', 'is_breaking']
    readonly_fields = ['view_count', 'created_at', 'updated_at']
    filter_horizontal = ['tags']
    inlines = [ArticleImageInline]
    date_hierarchy = 'published_at'

    fieldsets = (
        ('Article Info', {
            'fields': ('title', 'slug', 'short_description', 'content')
        }),
        ('Categorization', {
            'fields': ('category', 'subcategory', 'district', 'tags')
        }),
        ('Images & Media', {
            'fields': ('featured_image', 'featured_image_caption', 'video_url')
        }),
        ('Author & Publishing', {
            'fields': ('author', 'status', 'published_at')
        }),
        ('Display Flags', {
            'fields': ('is_featured', 'is_breaking', 'is_trending', 'allow_comments')
        }),
        ('SEO', {
            'classes': ('collapse',),
            'fields': ('meta_title', 'meta_description', 'meta_keywords')
        }),
        ('Statistics', {
            'classes': ('collapse',),
            'fields': ('view_count', 'created_at', 'updated_at')
        }),
    )


@admin.register(BreakingNews)
class BreakingNewsAdmin(admin.ModelAdmin):
    list_display = ['text', 'is_active', 'order', 'expires_at', 'created_at']
    list_filter = ['is_active']
    list_editable = ['is_active', 'order']
    search_fields = ['text']


@admin.register(ArticleView)
class ArticleViewAdmin(admin.ModelAdmin):
    list_display = ['article', 'ip_address', 'created_at']
    list_filter = ['created_at']
    readonly_fields = ['article', 'ip_address', 'user_agent', 'referrer',
                        'created_at', 'updated_at']
    date_hierarchy = 'created_at'

    def has_add_permission(self, request):
        return False