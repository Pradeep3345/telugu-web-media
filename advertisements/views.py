"""
Advertisement management views.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Sum, Avg, Count
from django.http import JsonResponse, HttpResponseRedirect
from django.views.decorators.http import require_POST
from django.utils import timezone

from accounts.decorators import editor_required
from accounts.utils import log_activity
from .models import Advertisement
from .forms import AdvertisementForm


# ============================================================
# ADVERTISEMENT LIST
# ============================================================

@login_required(login_url='accounts:login')
@editor_required
def ad_list(request):
    """List all advertisements with filters."""
    ads = Advertisement.objects.all()

    # Search
    search_query = request.GET.get('q', '').strip()
    if search_query:
        ads = ads.filter(
            Q(title__icontains=search_query) |
            Q(advertiser_name__icontains=search_query)
        )

    # Filters
    position_filter = request.GET.get('position', '')
    if position_filter:
        ads = ads.filter(position=position_filter)

    status_filter = request.GET.get('status', '')
    if status_filter == 'active':
        ads = ads.filter(is_active=True)
    elif status_filter == 'inactive':
        ads = ads.filter(is_active=False)
    elif status_filter == 'expired':
        ads = ads.filter(end_date__lt=timezone.now())
    elif status_filter == 'scheduled':
        ads = ads.filter(start_date__gt=timezone.now())

    type_filter = request.GET.get('type', '')
    if type_filter:
        ads = ads.filter(ad_type=type_filter)

    # Sorting
    sort_by = request.GET.get('sort', '-created_at')
    valid_sorts = ['-created_at', 'created_at', '-click_count',
                   '-impression_count', 'title', 'position']
    if sort_by in valid_sorts:
        ads = ads.order_by(sort_by)

    # Overall statistics
    overall_stats = {
        'total_ads': Advertisement.objects.count(),
        'active_ads': Advertisement.objects.filter(is_active=True).count(),
        'total_impressions': Advertisement.objects.aggregate(
            total=Sum('impression_count'))['total'] or 0,
        'total_clicks': Advertisement.objects.aggregate(
            total=Sum('click_count'))['total'] or 0,
    }

    # Calculate overall CTR
    if overall_stats['total_impressions'] > 0:
        overall_stats['overall_ctr'] = round(
            (overall_stats['total_clicks'] / overall_stats['total_impressions']) * 100, 2
        )
    else:
        overall_stats['overall_ctr'] = 0

    # Pagination
    paginator = Paginator(ads, 15)
    page = request.GET.get('page')
    ads_page = paginator.get_page(page)

    context = {
        'page_title': 'Advertisements',
        'ads': ads_page,
        'now': timezone.now(),
        'search_query': search_query,
        'position_filter': position_filter,
        'status_filter': status_filter,
        'type_filter': type_filter,
        'sort_by': sort_by,
        'position_choices': Advertisement.POSITION_CHOICES,
        'type_choices': Advertisement.AD_TYPE_CHOICES,
        'overall_stats': overall_stats,
        'total_count': paginator.count,
    }
    return render(request, 'dashboard/advertisements/list.html', context)


# ============================================================
# CREATE ADVERTISEMENT
# ============================================================

@login_required(login_url='accounts:login')
@editor_required
def ad_create(request):
    """Create a new advertisement."""
    if request.method == 'POST':
        form = AdvertisementForm(request.POST, request.FILES)
        if form.is_valid():
            ad = form.save()
            log_activity(
                user=request.user,
                action='create',
                description=f"Created advertisement: {ad.title}",
                request=request
            )
            messages.success(request, f"Advertisement '{ad.title}' created successfully!")
            return redirect('advertisements:ad_list')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = AdvertisementForm()

    context = {
        'page_title': 'New Advertisement',
        'form': form,
        'is_edit': False,
        'position_choices': Advertisement.POSITION_CHOICES,
    }
    return render(request, 'dashboard/advertisements/form.html', context)


# ============================================================
# EDIT ADVERTISEMENT
# ============================================================

@login_required(login_url='accounts:login')
@editor_required
def ad_edit(request, ad_id):
    """Edit existing advertisement."""
    ad = get_object_or_404(Advertisement, id=ad_id)

    if request.method == 'POST':
        form = AdvertisementForm(request.POST, request.FILES, instance=ad)
        if form.is_valid():
            ad = form.save()
            log_activity(
                user=request.user,
                action='update',
                description=f"Updated advertisement: {ad.title}",
                request=request
            )
            messages.success(request, f"Advertisement '{ad.title}' updated successfully!")
            return redirect('advertisements:ad_list')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = AdvertisementForm(instance=ad)

    context = {
        'page_title': f'Edit: {ad.title}',
        'form': form,
        'ad': ad,
        'is_edit': True,
        'position_choices': Advertisement.POSITION_CHOICES,
    }
    return render(request, 'dashboard/advertisements/form.html', context)


# ============================================================
# DELETE ADVERTISEMENT
# ============================================================

@login_required(login_url='accounts:login')
@editor_required
def ad_delete(request, ad_id):
    """Delete an advertisement."""
    ad = get_object_or_404(Advertisement, id=ad_id)

    if request.method == 'POST':
        title = ad.title
        ad.delete()
        log_activity(
            user=request.user,
            action='delete',
            description=f"Deleted advertisement: {title}",
            request=request
        )
        messages.success(request, f"Advertisement '{title}' deleted!")
        return redirect('advertisements:ad_list')

    context = {
        'page_title': 'Delete Advertisement',
        'ad': ad,
    }
    return render(request, 'dashboard/advertisements/delete.html', context)


# ============================================================
# AD ANALYTICS (Performance Dashboard)
# ============================================================

@login_required(login_url='accounts:login')
@editor_required
def ad_analytics(request):
    """Detailed analytics dashboard for advertisements."""

    # Top performing ads (by clicks)
    top_clicked = Advertisement.objects.filter(
        click_count__gt=0
    ).order_by('-click_count')[:10]

    # Top performing ads (by impressions)
    top_impressions = Advertisement.objects.filter(
        impression_count__gt=0
    ).order_by('-impression_count')[:10]

    # Ads by position
    ads_by_position = Advertisement.objects.values(
        'position'
    ).annotate(
        ad_count=Count('id'),
        total_clicks=Sum('click_count'),
        total_impressions=Sum('impression_count')
    ).order_by('-ad_count')

    # Add display names and CTR to position data
    position_dict = dict(Advertisement.POSITION_CHOICES)
    for item in ads_by_position:
        item['position_display'] = position_dict.get(item['position'], item['position'])
        impressions = item['total_impressions'] or 0
        clicks = item['total_clicks'] or 0
        item['ctr'] = round((clicks / impressions * 100), 2) if impressions > 0 else 0

    # Overall stats
    overall_stats = {
        'total_ads': Advertisement.objects.count(),
        'active_ads': Advertisement.objects.filter(is_active=True).count(),
        'expired_ads': Advertisement.objects.filter(end_date__lt=timezone.now()).count(),
        'scheduled_ads': Advertisement.objects.filter(start_date__gt=timezone.now()).count(),
        'total_impressions': Advertisement.objects.aggregate(
            total=Sum('impression_count'))['total'] or 0,
        'total_clicks': Advertisement.objects.aggregate(
            total=Sum('click_count'))['total'] or 0,
    }

    if overall_stats['total_impressions'] > 0:
        overall_stats['overall_ctr'] = round(
            (overall_stats['total_clicks'] / overall_stats['total_impressions']) * 100, 2
        )
    else:
        overall_stats['overall_ctr'] = 0

    context = {
        'page_title': 'Ad Analytics',
        'top_clicked': top_clicked,
        'top_impressions': top_impressions,
        'ads_by_position': ads_by_position,
        'overall_stats': overall_stats,
    }
    return render(request, 'dashboard/advertisements/analytics.html', context)


# ============================================================
# QUICK TOGGLE (AJAX)
# ============================================================

@login_required(login_url='accounts:login')
@editor_required
@require_POST
def ad_quick_toggle(request, ad_id):
    """Quickly toggle ad active status."""
    ad = get_object_or_404(Advertisement, id=ad_id)
    ad.is_active = not ad.is_active
    ad.save(update_fields=['is_active'])

    return JsonResponse({
        'success': True,
        'is_active': ad.is_active,
        'message': 'Updated successfully'
    })


# ============================================================
# BULK ACTIONS
# ============================================================

@login_required(login_url='accounts:login')
@editor_required
@require_POST
def ad_bulk_action(request):
    """Handle bulk actions on advertisements."""
    action = request.POST.get('action')
    ad_ids = request.POST.getlist('ad_ids')

    if not ad_ids:
        messages.warning(request, "No advertisements selected.")
        return redirect('advertisements:ad_list')

    ads = Advertisement.objects.filter(id__in=ad_ids)
    count = ads.count()

    if action == 'activate':
        ads.update(is_active=True)
        messages.success(request, f"{count} ad(s) activated.")

    elif action == 'deactivate':
        ads.update(is_active=False)
        messages.success(request, f"{count} ad(s) deactivated.")

    elif action == 'delete':
        ads.delete()
        messages.success(request, f"{count} ad(s) deleted.")
        log_activity(request.user, 'delete', f"Bulk deleted {count} ads", request)

    elif action == 'reset_stats':
        ads.update(impression_count=0, click_count=0)
        messages.success(request, f"Statistics reset for {count} ad(s).")

    return redirect('advertisements:ad_list')


# ============================================================
# AD CLICK TRACKING (Public route - no auth required)
# ============================================================

def ad_click(request, ad_id):
    """
    Track ad click and redirect to target URL.
    This is the URL users actually click on the frontend.
    """
    ad = get_object_or_404(Advertisement, id=ad_id, is_active=True)

    # Increment click count
    ad.increment_click()

    # Redirect to target URL
    if ad.target_url:
        return HttpResponseRedirect(ad.target_url)

    # Fallback to homepage
    return HttpResponseRedirect('/')


# ============================================================
# AD IMPRESSION TRACKING (AJAX - called when ad is displayed)
# ============================================================

@require_POST
def ad_impression(request, ad_id):
    """Track ad impression (AJAX endpoint)."""
    try:
        ad = Advertisement.objects.get(id=ad_id, is_active=True)
        ad.increment_impression()
        return JsonResponse({'success': True})
    except Advertisement.DoesNotExist:
        return JsonResponse({'success': False}, status=404)