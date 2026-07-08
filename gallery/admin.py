from django.contrib import admin
from .models import PhotoGallery, GalleryImage, VideoGallery


class GalleryImageInline(admin.TabularInline):
    model = GalleryImage
    extra = 1


@admin.register(PhotoGallery)
class PhotoGalleryAdmin(admin.ModelAdmin):
    list_display = ['title', 'is_published', 'is_featured',
                    'image_count', 'view_count', 'created_at']
    list_filter = ['is_published', 'is_featured']
    list_editable = ['is_published', 'is_featured']
    search_fields = ['title', 'description']
    inlines = [GalleryImageInline]


@admin.register(VideoGallery)
class VideoGalleryAdmin(admin.ModelAdmin):
    list_display = ['title', 'is_published', 'is_featured', 'view_count', 'created_at']
    list_filter = ['is_published', 'is_featured']
    list_editable = ['is_published', 'is_featured']
    search_fields = ['title', 'description']