from django.contrib import admin
from .models import Advertisement


@admin.register(Advertisement)
class AdvertisementAdmin(admin.ModelAdmin):
    list_display = ['title', 'position', 'advertiser_name', 'is_active',
                    'start_date', 'end_date', 'impression_count', 'click_count', 'ctr']
    list_filter = ['position', 'is_active', 'ad_type']
    list_editable = ['is_active']
    search_fields = ['title', 'advertiser_name']
    readonly_fields = ['impression_count', 'click_count',
                        'created_at', 'updated_at']
    date_hierarchy = 'created_at'

    fieldsets = (
        ('Basic Info', {
            'fields': ('title', 'advertiser_name', 'position', 'order')
        }),
        ('Ad Content', {
            'fields': ('ad_type', 'image', 'html_code', 'target_url',
                       'alt_text', 'open_in_new_tab')
        }),
        ('Schedule', {
            'fields': ('start_date', 'end_date', 'is_active')
        }),
        ('Statistics', {
            'classes': ('collapse',),
            'fields': ('impression_count', 'click_count',
                       'created_at', 'updated_at')
        }),
    )