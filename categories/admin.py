from django.contrib import admin
from .models import Category, SubCategory, District


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'name_english', 'slug', 'order',
                    'show_in_menu', 'show_on_homepage', 'is_active']
    list_filter = ['is_active', 'show_in_menu', 'show_on_homepage']
    list_editable = ['order', 'show_in_menu', 'show_on_homepage', 'is_active']
    search_fields = ['name', 'name_english']
    prepopulated_fields = {}


@admin.register(SubCategory)
class SubCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'order', 'is_active']
    list_filter = ['category', 'is_active']
    list_editable = ['order', 'is_active']
    search_fields = ['name', 'name_english']


@admin.register(District)
class DistrictAdmin(admin.ModelAdmin):
    list_display = ['name', 'name_english', 'state', 'is_active']
    list_filter = ['state', 'is_active']
    search_fields = ['name', 'name_english']