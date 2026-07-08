"""
Gallery views - Both frontend & dashboard.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, F
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from accounts.decorators import editor_required
from accounts.utils import log_activity
from .models import PhotoGallery, GalleryImage, VideoGallery
from .forms import PhotoGalleryForm, VideoGalleryForm


# ============================================================
# FRONTEND - Photo Gallery List
# ============================================================

def photo_gallery_list(request):
    """List all photo galleries."""
    galleries = PhotoGallery.objects.filter(
        is_published=True
    ).order_by('-created_at')

    paginator = Paginator(galleries, 12)
    page = request.GET.get('page')
    galleries_page = paginator.get_page(page)

    context = {
        'galleries': galleries_page,
        'total_count': paginator.count,
        'page_title': 'ఫోటో గ్యాలరీ',
    }
    return render(request, 'frontend/gallery/photo_list.html', context)


def photo_gallery_detail(request, slug):
    """Photo gallery detail with lightbox."""
    gallery = get_object_or_404(
        PhotoGallery.objects.prefetch_related('images'),
        slug=slug,
        is_published=True
    )

    # Increment view count
    PhotoGallery.objects.filter(id=gallery.id).update(view_count=F('view_count') + 1)

    # Related galleries
    related_galleries = PhotoGallery.objects.filter(
        is_published=True
    ).exclude(id=gallery.id).order_by('-created_at')[:4]

    context = {
        'gallery': gallery,
        'related_galleries': related_galleries,
        'page_title': gallery.title,
    }
    return render(request, 'frontend/gallery/photo_detail.html', context)


# ============================================================
# FRONTEND - Video Gallery
# ============================================================

def video_list(request):
    """List all videos."""
    videos = VideoGallery.objects.filter(
        is_published=True
    ).order_by('-created_at')

    paginator = Paginator(videos, 12)
    page = request.GET.get('page')
    videos_page = paginator.get_page(page)

    context = {
        'videos': videos_page,
        'total_count': paginator.count,
        'page_title': 'వీడియోలు',
    }
    return render(request, 'frontend/gallery/video_list.html', context)


def video_detail(request, slug):
    """Video detail page."""
    video = get_object_or_404(VideoGallery, slug=slug, is_published=True)

    # Increment view count
    VideoGallery.objects.filter(id=video.id).update(view_count=F('view_count') + 1)

    # Related videos
    related_videos = VideoGallery.objects.filter(
        is_published=True
    ).exclude(id=video.id).order_by('-created_at')[:4]

    context = {
        'video': video,
        'related_videos': related_videos,
        'page_title': video.title,
    }
    return render(request, 'frontend/gallery/video_detail.html', context)


# ============================================================
# DASHBOARD - Photo Gallery
# ============================================================

@login_required(login_url='accounts:login')
@editor_required
def dashboard_photo_list(request):
    """Dashboard: List all photo galleries."""
    galleries = PhotoGallery.objects.all().order_by('-created_at')

    search_query = request.GET.get('q', '').strip()
    if search_query:
        galleries = galleries.filter(title__icontains=search_query)

    paginator = Paginator(galleries, 15)
    page = request.GET.get('page')
    galleries_page = paginator.get_page(page)

    context = {
        'page_title': 'Photo Galleries',
        'galleries': galleries_page,
        'search_query': search_query,
        'total_count': paginator.count,
    }
    return render(request, 'dashboard/gallery/photo_list.html', context)


@login_required(login_url='accounts:login')
@editor_required
def dashboard_photo_create(request):
    """Create new photo gallery."""
    if request.method == 'POST':
        form = PhotoGalleryForm(request.POST, request.FILES)
        if form.is_valid():
            gallery = form.save()

            # Save uploaded images
            images = request.FILES.getlist('gallery_images')
            for idx, img in enumerate(images):
                GalleryImage.objects.create(
                    gallery=gallery,
                    image=img,
                    order=idx
                )

            log_activity(request.user, 'create',
                       f"Created photo gallery: {gallery.title}", request)
            messages.success(request, f"Gallery '{gallery.title}' created!")
            return redirect('gallery:dashboard_photo_edit', gallery_id=gallery.id)
    else:
        form = PhotoGalleryForm()

    context = {
        'page_title': 'New Photo Gallery',
        'form': form,
        'is_edit': False,
    }
    return render(request, 'dashboard/gallery/photo_form.html', context)


@login_required(login_url='accounts:login')
@editor_required
def dashboard_photo_edit(request, gallery_id):
    """Edit photo gallery."""
    gallery = get_object_or_404(PhotoGallery, id=gallery_id)

    if request.method == 'POST':
        form = PhotoGalleryForm(request.POST, request.FILES, instance=gallery)
        if form.is_valid():
            gallery = form.save()

            # Add new images
            images = request.FILES.getlist('gallery_images')
            existing_count = gallery.images.count()
            for idx, img in enumerate(images):
                GalleryImage.objects.create(
                    gallery=gallery,
                    image=img,
                    order=existing_count + idx
                )

            log_activity(request.user, 'update',
                       f"Updated gallery: {gallery.title}", request)
            messages.success(request, f"Gallery updated!")
            return redirect('gallery:dashboard_photo_edit', gallery_id=gallery.id)
    else:
        form = PhotoGalleryForm(instance=gallery)

    context = {
        'page_title': f'Edit: {gallery.title}',
        'form': form,
        'gallery': gallery,
        'is_edit': True,
    }
    return render(request, 'dashboard/gallery/photo_form.html', context)


@login_required(login_url='accounts:login')
@editor_required
@require_POST
def dashboard_photo_delete(request, gallery_id):
    """Delete photo gallery."""
    gallery = get_object_or_404(PhotoGallery, id=gallery_id)
    title = gallery.title
    gallery.delete()
    log_activity(request.user, 'delete', f"Deleted gallery: {title}", request)
    messages.success(request, f"Gallery '{title}' deleted!")
    return redirect('gallery:dashboard_photo_list')


@login_required(login_url='accounts:login')
@editor_required
@require_POST
def dashboard_gallery_image_delete(request, image_id):
    """Delete a single gallery image (AJAX)."""
    image = get_object_or_404(GalleryImage, id=image_id)
    image.delete()
    return JsonResponse({'success': True})


# ============================================================
# DASHBOARD - Videos
# ============================================================

@login_required(login_url='accounts:login')
@editor_required
def dashboard_video_list(request):
    """Dashboard: List all videos."""
    videos = VideoGallery.objects.all().order_by('-created_at')

    search_query = request.GET.get('q', '').strip()
    if search_query:
        videos = videos.filter(title__icontains=search_query)

    paginator = Paginator(videos, 15)
    page = request.GET.get('page')
    videos_page = paginator.get_page(page)

    context = {
        'page_title': 'Videos',
        'videos': videos_page,
        'search_query': search_query,
        'total_count': paginator.count,
    }
    return render(request, 'dashboard/gallery/video_list.html', context)


@login_required(login_url='accounts:login')
@editor_required
def dashboard_video_create(request):
    """Create new video."""
    if request.method == 'POST':
        form = VideoGalleryForm(request.POST, request.FILES)
        if form.is_valid():
            video = form.save()
            log_activity(request.user, 'create',
                       f"Added video: {video.title}", request)
            messages.success(request, f"Video '{video.title}' added!")
            return redirect('gallery:dashboard_video_list')
    else:
        form = VideoGalleryForm()

    context = {
        'page_title': 'Add Video',
        'form': form,
        'is_edit': False,
    }
    return render(request, 'dashboard/gallery/video_form.html', context)


@login_required(login_url='accounts:login')
@editor_required
def dashboard_video_edit(request, video_id):
    """Edit video."""
    video = get_object_or_404(VideoGallery, id=video_id)

    if request.method == 'POST':
        form = VideoGalleryForm(request.POST, request.FILES, instance=video)
        if form.is_valid():
            video = form.save()
            messages.success(request, f"Video updated!")
            return redirect('gallery:dashboard_video_list')
    else:
        form = VideoGalleryForm(instance=video)

    context = {
        'page_title': f'Edit: {video.title}',
        'form': form,
        'video': video,
        'is_edit': True,
    }
    return render(request, 'dashboard/gallery/video_form.html', context)


@login_required(login_url='accounts:login')
@editor_required
@require_POST
def dashboard_video_delete(request, video_id):
    """Delete video."""
    video = get_object_or_404(VideoGallery, id=video_id)
    title = video.title
    video.delete()
    log_activity(request.user, 'delete', f"Deleted video: {title}", request)
    messages.success(request, f"Video '{title}' deleted!")
    return redirect('gallery:dashboard_video_list')