"""
News article management views for the dashboard.
"""
from django.views.decorators.cache import cache_page, never_cache
from django.utils.decorators import method_decorator
from django.core.cache import cache

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.utils import timezone

from accounts.decorators import reporter_required, editor_required
from accounts.utils import log_activity
from .models import Article, ArticleImage, Tag, BreakingNews, ArticleView
from .forms import ArticleForm, BreakingNewsForm
from categories.models import Category, SubCategory

# ============================================================
# ARTICLE LIST
# ============================================================

@login_required(login_url='accounts:login')
@reporter_required
def article_list(request):
    """List all articles with filters and search."""
    user = request.user
    is_admin = user.profile.is_editor

    # Base queryset
    if is_admin:
        articles = Article.objects.all()
    else:
        # Reporters see only their own articles
        articles = Article.objects.filter(author=user)

    articles = articles.select_related('category', 'author', 'subcategory')

    # Search
    search_query = request.GET.get('q', '').strip()
    if search_query:
        articles = articles.filter(
            Q(title__icontains=search_query) |
            Q(short_description__icontains=search_query) |
            Q(content__icontains=search_query)
        )

    # Filters
    status_filter = request.GET.get('status', '')
    if status_filter:
        articles = articles.filter(status=status_filter)

    category_filter = request.GET.get('category', '')
    if category_filter:
        articles = articles.filter(category_id=category_filter)

    author_filter = request.GET.get('author', '')
    if author_filter and is_admin:
        articles = articles.filter(author_id=author_filter)

    flag_filter = request.GET.get('flag', '')
    if flag_filter == 'featured':
        articles = articles.filter(is_featured=True)
    elif flag_filter == 'breaking':
        articles = articles.filter(is_breaking=True)
    elif flag_filter == 'trending':
        articles = articles.filter(is_trending=True)

    # Sorting
    sort_by = request.GET.get('sort', '-created_at')
    valid_sorts = ['-created_at', 'created_at', '-published_at',
                   'published_at', '-view_count', 'title']
    if sort_by in valid_sorts:
        articles = articles.order_by(sort_by)

    # Pagination
    paginator = Paginator(articles, 15)
    page = request.GET.get('page')
    articles_page = paginator.get_page(page)

    # For filter dropdowns
    categories = Category.objects.filter(is_active=True).order_by('order')

    from django.contrib.auth.models import User
    authors = User.objects.filter(articles__isnull=False).distinct() if is_admin else None

    context = {
        'page_title': 'Articles',
        'articles': articles_page,
        'search_query': search_query,
        'status_filter': status_filter,
        'category_filter': category_filter,
        'author_filter': author_filter,
        'flag_filter': flag_filter,
        'sort_by': sort_by,
        'categories': categories,
        'authors': authors,
        'status_choices': Article.STATUS_CHOICES,
        'is_admin': is_admin,
        'total_count': paginator.count,
    }
    return render(request, 'dashboard/articles/list.html', context)


# ============================================================
# CREATE ARTICLE
# ============================================================

@login_required(login_url='accounts:login')
@reporter_required
def article_create(request):
    """Create a new article."""
    if request.method == 'POST':
        form = ArticleForm(request.POST, request.FILES)
        if form.is_valid():
            article = form.save(commit=False)
            article.author = request.user

            # Set published_at if publishing now
            if article.status == 'published' and not article.published_at:
                article.published_at = timezone.now()

            article.save()
            form.save_m2m()

            # Handle tags
            tags_input = form.cleaned_data.get('tags_input', '')
            if tags_input:
                tag_names = [t.strip() for t in tags_input.split(',') if t.strip()]
                for tag_name in tag_names:
                    tag, _ = Tag.objects.get_or_create(name=tag_name)
                    article.tags.add(tag)

            # Handle multiple gallery images
            gallery_images = request.FILES.getlist('gallery_images')
            for idx, img in enumerate(gallery_images):
                ArticleImage.objects.create(
                    article=article,
                    image=img,
                    order=idx
                )

            log_activity(
                user=request.user,
                action='create',
                description=f"Created article: {article.title}",
                request=request
            )

            messages.success(request, f"Article '{article.title}' created successfully!")

            # Redirect based on action
            if 'save_and_continue' in request.POST:
                return redirect('news:article_edit', article_id=article.id)
            return redirect('news:article_list')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = ArticleForm()

    context = {
        'page_title': 'New Article',
        'form': form,
        'is_edit': False,
        'categories': Category.objects.filter(is_active=True),
    }
    return render(request, 'dashboard/articles/form.html', context)


# ============================================================
# EDIT ARTICLE
# ============================================================

@login_required(login_url='accounts:login')
@reporter_required
def article_edit(request, article_id):
    """Edit existing article."""
    article = get_object_or_404(Article, id=article_id)

    # Permission check: Reporters can only edit their own
    if not request.user.profile.is_editor and article.author != request.user:
        messages.error(request, "You don't have permission to edit this article.")
        return redirect('news:article_list')

    if request.method == 'POST':
        form = ArticleForm(request.POST, request.FILES, instance=article)
        if form.is_valid():
            article = form.save()

            # Handle additional gallery images
            gallery_images = request.FILES.getlist('gallery_images')
            for idx, img in enumerate(gallery_images):
                ArticleImage.objects.create(
                    article=article,
                    image=img,
                    order=article.gallery_images.count() + idx
                )

            log_activity(
                user=request.user,
                action='update',
                description=f"Updated article: {article.title}",
                request=request
            )

            messages.success(request, f"Article '{article.title}' updated successfully!")

            if 'save_and_continue' in request.POST:
                return redirect('news:article_edit', article_id=article.id)
            return redirect('news:article_list')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = ArticleForm(instance=article)

    context = {
        'page_title': f'Edit: {article.title}',
        'form': form,
        'article': article,
        'is_edit': True,
        'categories': Category.objects.filter(is_active=True),
    }
    return render(request, 'dashboard/articles/form.html', context)


# ============================================================
# DELETE ARTICLE
# ============================================================

@login_required(login_url='accounts:login')
@reporter_required
def article_delete(request, article_id):
    """Delete an article."""
    article = get_object_or_404(Article, id=article_id)

    # Permission check
    if not request.user.profile.is_editor and article.author != request.user:
        messages.error(request, "You don't have permission to delete this article.")
        return redirect('news:article_list')

    if request.method == 'POST':
        title = article.title
        article.delete()
        log_activity(
            user=request.user,
            action='delete',
            description=f"Deleted article: {title}",
            request=request
        )
        messages.success(request, f"Article '{title}' deleted successfully!")
        return redirect('news:article_list')

    context = {
        'page_title': 'Delete Article',
        'article': article,
    }
    return render(request, 'dashboard/articles/delete.html', context)


# ============================================================
# DELETE GALLERY IMAGE (AJAX)
# ============================================================

@login_required(login_url='accounts:login')
@reporter_required
@require_POST
def delete_gallery_image(request, image_id):
    """Delete a gallery image (AJAX)."""
    image = get_object_or_404(ArticleImage, id=image_id)

    # Permission check
    if not request.user.profile.is_editor and image.article.author != request.user:
        return JsonResponse({'success': False, 'message': 'Permission denied'}, status=403)

    image.delete()
    return JsonResponse({'success': True, 'message': 'Image deleted'})


# ============================================================
# BULK ACTIONS
# ============================================================

@login_required(login_url='accounts:login')
@editor_required
@require_POST
def article_bulk_action(request):
    """Handle bulk actions on articles."""
    action = request.POST.get('action')
    article_ids = request.POST.getlist('article_ids')

    if not article_ids:
        messages.warning(request, "No articles selected.")
        return redirect('news:article_list')

    articles = Article.objects.filter(id__in=article_ids)
    count = articles.count()

    if action == 'publish':
        articles.update(status='published', published_at=timezone.now())
        messages.success(request, f"{count} article(s) published.")
        log_activity(request.user, 'publish', f"Bulk published {count} articles", request)

    elif action == 'unpublish':
        articles.update(status='draft')
        messages.success(request, f"{count} article(s) moved to draft.")
        log_activity(request.user, 'unpublish', f"Bulk unpublished {count} articles", request)

    elif action == 'archive':
        articles.update(status='archived')
        messages.success(request, f"{count} article(s) archived.")

    elif action == 'feature':
        articles.update(is_featured=True)
        messages.success(request, f"{count} article(s) marked as featured.")

    elif action == 'unfeature':
        articles.update(is_featured=False)
        messages.success(request, f"{count} article(s) unmarked as featured.")

    elif action == 'delete':
        articles.delete()
        messages.success(request, f"{count} article(s) deleted.")
        log_activity(request.user, 'delete', f"Bulk deleted {count} articles", request)

    return redirect('news:article_list')


# ============================================================
# QUICK TOGGLE (AJAX)
# ============================================================

@login_required(login_url='accounts:login')
@reporter_required
@require_POST
def article_quick_toggle(request, article_id):
    """Quickly toggle featured/breaking/trending status via AJAX."""
    article = get_object_or_404(Article, id=article_id)

    # Permission check
    if not request.user.profile.is_editor and article.author != request.user:
        return JsonResponse({'success': False, 'message': 'Permission denied'}, status=403)

    field = request.POST.get('field')
    if field not in ['is_featured', 'is_breaking', 'is_trending']:
        return JsonResponse({'success': False, 'message': 'Invalid field'}, status=400)

    current_value = getattr(article, field)
    setattr(article, field, not current_value)
    article.save(update_fields=[field])

    return JsonResponse({
        'success': True,
        'new_value': getattr(article, field),
        'message': 'Updated successfully'
    })


# ============================================================
# GET SUBCATEGORIES (AJAX) - for category dropdown
# ============================================================

@login_required(login_url='accounts:login')
@reporter_required
def get_subcategories(request):
    """Return subcategories for a given category (AJAX)."""
    category_id = request.GET.get('category_id')

    if not category_id:
        return JsonResponse({'subcategories': []})

    subcategories = SubCategory.objects.filter(
        category_id=category_id,
        is_active=True
    ).values('id', 'name')

    return JsonResponse({'subcategories': list(subcategories)})


# ============================================================
# BREAKING NEWS MANAGEMENT
# ============================================================

@login_required(login_url='accounts:login')
@editor_required
def breaking_news_list(request):
    """List all breaking news entries."""
    breaking_news = BreakingNews.objects.select_related('article').order_by('order', '-created_at')

    paginator = Paginator(breaking_news, 20)
    page = request.GET.get('page')
    breaking_page = paginator.get_page(page)

    context = {
        'page_title': 'Breaking News',
        'breaking_news': breaking_page,
    }
    return render(request, 'dashboard/breaking_news/list.html', context)


@login_required(login_url='accounts:login')
@editor_required
def breaking_news_create(request):
    """Create new breaking news entry."""
    if request.method == 'POST':
        form = BreakingNewsForm(request.POST)
        if form.is_valid():
            breaking = form.save()
            log_activity(request.user, 'create', f"Created breaking news: {breaking.text[:50]}", request)
            messages.success(request, "Breaking news created!")
            return redirect('news:breaking_news_list')
    else:
        form = BreakingNewsForm()

    context = {
        'page_title': 'Add Breaking News',
        'form': form,
        'is_edit': False,
    }
    return render(request, 'dashboard/breaking_news/form.html', context)


@login_required(login_url='accounts:login')
@editor_required
def breaking_news_edit(request, breaking_id):
    """Edit breaking news entry."""
    breaking = get_object_or_404(BreakingNews, id=breaking_id)

    if request.method == 'POST':
        form = BreakingNewsForm(request.POST, instance=breaking)
        if form.is_valid():
            form.save()
            log_activity(request.user, 'update', f"Updated breaking news", request)
            messages.success(request, "Breaking news updated!")
            return redirect('news:breaking_news_list')
    else:
        form = BreakingNewsForm(instance=breaking)

    context = {
        'page_title': 'Edit Breaking News',
        'form': form,
        'is_edit': True,
        'breaking': breaking,
    }
    return render(request, 'dashboard/breaking_news/form.html', context)


@login_required(login_url='accounts:login')
@editor_required
@require_POST
def breaking_news_delete(request, breaking_id):
    """Delete breaking news entry."""
    breaking = get_object_or_404(BreakingNews, id=breaking_id)
    breaking.delete()
    log_activity(request.user, 'delete', f"Deleted breaking news", request)
    messages.success(request, "Breaking news deleted!")
    return redirect('news:breaking_news_list')

# ============================================================
# FRONTEND VIEWS
# ============================================================

# ============================================================
# FRONTEND - HOME PAGE
# ============================================================

@cache_page(60 * 5)
def home(request):
    """Optimized homepage with multiple sections."""
    from django.db.models import Count, Q, Prefetch
    from categories.models import Category
    from advertisements.models import Advertisement

    # ============================================================
    # HERO CAROUSEL - 5 recent articles
    # ============================================================
    carousel_articles = list(Article.objects.filter(
        status='published'
    ).select_related('category', 'author', 'author__profile').order_by('-published_at')[:10])

    # Side featured (next 3 articles after carousel)
    side_featured = list(Article.objects.filter(
        status='published'
    ).exclude(
        id__in=[a.id for a in carousel_articles]
    ).select_related('category', 'author', 'author__profile').order_by('-published_at')[:3])

    # ============================================================
    # LATEST NEWS (excluding carousel and side featured)
    # ============================================================
    shown_ids = [a.id for a in carousel_articles] + [a.id for a in side_featured]
    latest_articles = list(Article.objects.filter(
        status='published'
    ).exclude(
        id__in=shown_ids
    ).select_related('category', 'author', 'author__profile').order_by('-published_at')[:12])

    # ============================================================
    # CATEGORY-WISE SECTIONS - Optimized
    # ============================================================
    homepage_categories = Category.objects.filter(
        is_active=True,
        show_on_homepage=True
    ).order_by('order')[:6]

    category_sections = []
    for category in homepage_categories:
        cat_articles = list(Article.objects.filter(
            category=category,
            status='published'
        ).select_related('author', 'author__profile').order_by('-published_at')[:5])

        if cat_articles:
            category_sections.append({
                'category': category,
                'articles': cat_articles,
                'main_article': cat_articles[0],
                'sub_articles': cat_articles[1:5],
            })

    # ============================================================
    # SIDEBAR WIDGETS
    # ============================================================
    trending_articles = list(Article.objects.filter(
        status='published',
        is_trending=True
    ).only('id', 'title', 'slug', 'view_count', 'published_at').order_by('-view_count')[:5])

    if not trending_articles:
        trending_articles = list(Article.objects.filter(
            status='published'
        ).only('id', 'title', 'slug', 'view_count', 'published_at').order_by('-view_count')[:5])

    from datetime import timedelta
    week_ago = timezone.now() - timedelta(days=7)
    most_read = list(Article.objects.filter(
        status='published',
        published_at__gte=week_ago
    ).select_related('category').only(
        'id', 'title', 'slug', 'view_count', 'featured_image', 'published_at', 'category__name', 'category__color'
    ).order_by('-view_count')[:5])

    if not most_read:
        most_read = list(Article.objects.filter(
            status='published'
        ).select_related('category').only(
            'id', 'title', 'slug', 'view_count', 'featured_image', 'published_at', 'category__name', 'category__color'
        ).order_by('-view_count')[:5])

    # ============================================================
    # PHOTO GALLERY (optimized)
    # ============================================================
    photo_galleries = []
    try:
        from gallery.models import PhotoGallery
        photo_galleries = list(PhotoGallery.objects.filter(
            is_published=True
        ).only('id', 'title', 'slug', 'cover_image', 'view_count').order_by('-created_at')[:6])
    except Exception:
        pass

    # ============================================================
    # VIDEO NEWS
    # ============================================================
    video_articles = list(Article.objects.filter(
        status='published'
    ).exclude(
        video_url=''
    ).only('id', 'title', 'slug', 'video_url', 'featured_image').order_by('-published_at')[:4])

    # ============================================================
    # POPULAR TAGS
    # ============================================================
    popular_tags = list(Tag.objects.annotate(
        article_count=Count('articles', filter=Q(articles__status='published'))
    ).filter(article_count__gt=0).order_by('-article_count')[:20])

    # ============================================================
    # TOP AUTHORS
    # ============================================================
    from django.contrib.auth.models import User
    top_authors = list(User.objects.filter(
        articles__status='published',
        profile__is_active_author=True
    ).annotate(
        published_count=Count('articles', filter=Q(articles__status='published'))
    ).select_related('profile').order_by('-published_count')[:5])

    context = {
        'carousel_articles': carousel_articles,
        'side_featured': side_featured,
        'latest_articles': latest_articles,
        'category_sections': category_sections,
        'trending_articles': trending_articles,
        'most_read': most_read,
        'photo_galleries': photo_galleries,
        'video_articles': video_articles,
        'popular_tags': popular_tags,
        'top_authors': top_authors,
    }
    return render(request, 'frontend/home.html', context)


# ============================================================
#  Article detail placeholder (for frontend - Module 10)
# ============================================================

def article_detail(request, slug):
    """
    Complete article detail view with related articles, navigation, etc.
    """
    from django.db.models import Q, F
    from accounts.utils import get_client_ip, get_user_agent

    # Get the article
    article = get_object_or_404(
        Article.objects.select_related(
            'category', 'subcategory', 'author', 'district'
        ).prefetch_related('tags', 'gallery_images'),
        slug=slug,
        status='published'
    )

    # ============================================================
    # INCREMENT VIEW COUNT
    # ============================================================
    # Track unique views (one per IP per 24 hours)
    ip = get_client_ip(request)
    user_agent = get_user_agent(request)

    from datetime import timedelta
    recent_view = ArticleView.objects.filter(
        article=article,
        ip_address=ip,
        created_at__gte=timezone.now() - timedelta(hours=24)
    ).exists()

    if not recent_view:
        # Create view record
        ArticleView.objects.create(
            article=article,
            ip_address=ip,
            user_agent=user_agent,
            referrer=request.META.get('HTTP_REFERER', '')[:200]
        )
        # Increment counter
        Article.objects.filter(id=article.id).update(view_count=F('view_count') + 1)

    # ============================================================
    # RELATED ARTICLES (same category)
    # ============================================================
    related_articles = Article.objects.filter(
        category=article.category,
        status='published'
    ).exclude(
        id=article.id
    ).select_related('category').order_by('-published_at')[:4]

    # ============================================================
    # PREVIOUS & NEXT ARTICLES
    # ============================================================
    prev_article = Article.objects.filter(
        status='published',
        published_at__lt=article.published_at
    ).order_by('-published_at').first()

    next_article = Article.objects.filter(
        status='published',
        published_at__gt=article.published_at
    ).order_by('published_at').first()

    # ============================================================
    # MORE FROM AUTHOR
    # ============================================================
    author_articles = Article.objects.filter(
        author=article.author,
        status='published'
    ).exclude(id=article.id).order_by('-published_at')[:3]

    # ============================================================
    # POPULAR ARTICLES (for sidebar)
    # ============================================================
    popular_articles = Article.objects.filter(
        status='published'
    ).exclude(id=article.id).order_by('-view_count')[:5]

    # ============================================================
    # BUILD ABSOLUTE URL FOR SOCIAL SHARING
    # ============================================================
    article_url = request.build_absolute_uri(article.get_absolute_url())

    context = {
        'article': article,
        'related_articles': related_articles,
        'prev_article': prev_article,
        'next_article': next_article,
        'author_articles': author_articles,
        'popular_articles': popular_articles,
        'article_url': article_url,

        # SEO
        'page_title': article.meta_title or article.title,
        'meta_description': article.meta_description or article.short_description,
        'meta_keywords': article.meta_keywords,
    }
    return render(request, 'frontend/article_detail.html', context)

# ============================================================
# FRONTEND - CATEGORY PAGE
# ============================================================

@cache_page(60 * 3)  # Cache for 3 minutes
def category_view(request, slug):
    """
    Display all articles for a specific category.
    """
    from django.core.paginator import Paginator
    from categories.models import Category, SubCategory

    category = get_object_or_404(Category, slug=slug, is_active=True)

    # Base queryset
    articles = Article.objects.filter(
        category=category,
        status='published'
    ).select_related('category', 'author', 'subcategory').order_by('-published_at')

    # Sub-category filter
    subcategory_slug = request.GET.get('sub')
    selected_subcategory = None
    if subcategory_slug:
        selected_subcategory = SubCategory.objects.filter(
            category=category,
            slug=subcategory_slug
        ).first()
        if selected_subcategory:
            articles = articles.filter(subcategory=selected_subcategory)

    # Sort options
    sort_by = request.GET.get('sort', 'latest')
    if sort_by == 'popular':
        articles = articles.order_by('-view_count', '-published_at')
    elif sort_by == 'oldest':
        articles = articles.order_by('published_at')
    else:  # latest
        articles = articles.order_by('-published_at')

    # Featured article (first one)
    featured = articles.first()
    other_articles = articles[1:] if featured else articles

    # Pagination
    paginator = Paginator(other_articles, 12)
    page = request.GET.get('page')
    articles_page = paginator.get_page(page)

    # Sub-categories for filter
    subcategories = SubCategory.objects.filter(
        category=category,
        is_active=True
    ).order_by('order', 'name')

    # Related categories
    related_categories = Category.objects.filter(
        is_active=True
    ).exclude(id=category.id).order_by('order')[:8]

    context = {
        'category': category,
        'featured': featured,
        'articles': articles_page,
        'subcategories': subcategories,
        'selected_subcategory': selected_subcategory,
        'sort_by': sort_by,
        'related_categories': related_categories,
        'total_count': paginator.count + (1 if featured else 0),
        'page_title': category.meta_title or category.name,
        'meta_description': category.meta_description or f"{category.name} - తాజా వార్తలు",
    }
    return render(request, 'frontend/category.html', context)


# ============================================================
# FRONTEND - DISTRICT PAGE
# ============================================================

@cache_page(60 * 3)
def district_view(request, slug):
    """
    Display all articles for a specific district.
    """
    from django.core.paginator import Paginator
    from categories.models import District

    district = get_object_or_404(District, slug=slug, is_active=True)

    articles = Article.objects.filter(
        district=district,
        status='published'
    ).select_related('category', 'author').order_by('-published_at')

    # Sort
    sort_by = request.GET.get('sort', 'latest')
    if sort_by == 'popular':
        articles = articles.order_by('-view_count', '-published_at')
    elif sort_by == 'oldest':
        articles = articles.order_by('published_at')

    # Pagination
    paginator = Paginator(articles, 12)
    page = request.GET.get('page')
    articles_page = paginator.get_page(page)

    # Related districts (same state)
    related_districts = District.objects.filter(
        state=district.state,
        is_active=True
    ).exclude(id=district.id).order_by('name')[:10]

    context = {
        'district': district,
        'articles': articles_page,
        'sort_by': sort_by,
        'related_districts': related_districts,
        'total_count': paginator.count,
        'page_title': f"{district.name} - జిల్లా వార్తలు",
    }
    return render(request, 'frontend/district.html', context)


# ============================================================
# FRONTEND - TAG PAGE
# ============================================================

@cache_page(60 * 3)
def tag_view(request, slug):
    """
    Display all articles for a specific tag.
    """
    from django.core.paginator import Paginator
    from django.db.models import Count, Q

    tag = get_object_or_404(Tag, slug=slug)

    articles = Article.objects.filter(
        tags=tag,
        status='published'
    ).select_related('category', 'author').order_by('-published_at')

    # Sort
    sort_by = request.GET.get('sort', 'latest')
    if sort_by == 'popular':
        articles = articles.order_by('-view_count', '-published_at')

    # Pagination
    paginator = Paginator(articles, 12)
    page = request.GET.get('page')
    articles_page = paginator.get_page(page)

    # Related tags (popular ones)
    related_tags = Tag.objects.annotate(
        count=Count('articles', filter=Q(articles__status='published'))
    ).filter(count__gt=0).exclude(id=tag.id).order_by('-count')[:15]

    context = {
        'tag': tag,
        'articles': articles_page,
        'sort_by': sort_by,
        'related_tags': related_tags,
        'total_count': paginator.count,
        'page_title': f"#{tag.name} - తాజా వార్తలు",
    }
    return render(request, 'frontend/tag.html', context)


# ============================================================
# FRONTEND - SEARCH PAGE
# ============================================================

def search_view(request):
    """
    Search articles by query string.
    """
    from django.core.paginator import Paginator
    from django.db.models import Q

    query = request.GET.get('q', '').strip()
    articles = Article.objects.none()
    total_count = 0

    if query:
        articles = Article.objects.filter(
            status='published'
        ).filter(
            Q(title__icontains=query) |
            Q(short_description__icontains=query) |
            Q(content__icontains=query) |
            Q(tags__name__icontains=query) |
            Q(category__name__icontains=query)
        ).select_related('category', 'author').distinct().order_by('-published_at')

        # Sort
        sort_by = request.GET.get('sort', 'relevance')
        if sort_by == 'latest':
            articles = articles.order_by('-published_at')
        elif sort_by == 'popular':
            articles = articles.order_by('-view_count', '-published_at')

        total_count = articles.count()

    # Pagination
    paginator = Paginator(articles, 12)
    page = request.GET.get('page')
    articles_page = paginator.get_page(page)

    context = {
        'query': query,
        'articles': articles_page,
        'total_count': total_count,
        'sort_by': request.GET.get('sort', 'relevance'),
        'page_title': f'"{query}" కోసం శోధన ఫలితాలు' if query else 'శోధన',
    }
    return render(request, 'frontend/search.html', context)


# ============================================================
# FRONTEND - ALL ARTICLES PAGE
# ============================================================

@cache_page(60 * 3)
def all_articles_view(request):
    """
    Display all published articles with filters.
    """
    from django.core.paginator import Paginator
    from categories.models import Category

    articles = Article.objects.filter(
        status='published'
    ).select_related('category', 'author').order_by('-published_at')

    # Filter by category
    category_slug = request.GET.get('category')
    selected_category = None
    if category_slug:
        selected_category = Category.objects.filter(slug=category_slug).first()
        if selected_category:
            articles = articles.filter(category=selected_category)

    # Sort
    sort_by = request.GET.get('sort', 'latest')
    if sort_by == 'popular':
        articles = articles.order_by('-view_count', '-published_at')
    elif sort_by == 'oldest':
        articles = articles.order_by('published_at')

    # Pagination
    paginator = Paginator(articles, 15)
    page = request.GET.get('page')
    articles_page = paginator.get_page(page)

    # All categories for filter dropdown
    categories = Category.objects.filter(is_active=True).order_by('order')

    context = {
        'articles': articles_page,
        'categories': categories,
        'selected_category': selected_category,
        'sort_by': sort_by,
        'total_count': paginator.count,
        'page_title': 'అన్ని వార్తలు',
    }
    return render(request, 'frontend/all_articles.html', context)


# ============================================================
# FRONTEND - ARCHIVE PAGE
# ============================================================

@cache_page(60 * 3)
def archive_view(request, year=None, month=None):
    """
    Date-wise archive of articles.
    """
    from django.core.paginator import Paginator
    from datetime import datetime

    articles = Article.objects.filter(status='published')

    title_parts = ['వార్తల ఆర్కైవ్']

    if year:
        articles = articles.filter(published_at__year=year)
        title_parts.append(str(year))

        if month:
            articles = articles.filter(published_at__month=month)
            month_name = datetime(int(year), int(month), 1).strftime('%B')
            title_parts.insert(1, month_name)

    articles = articles.select_related('category', 'author').order_by('-published_at')

    # Pagination
    paginator = Paginator(articles, 15)
    page = request.GET.get('page')
    articles_page = paginator.get_page(page)

    # Available years for sidebar
    from django.db.models.functions import ExtractYear
    available_years = Article.objects.filter(
        status='published'
    ).annotate(
        year=ExtractYear('published_at')
    ).values_list('year', flat=True).distinct().order_by('-year')

    context = {
        'articles': articles_page,
        'year': year,
        'month': month,
        'available_years': available_years,
        'total_count': paginator.count,
        'page_title': ' - '.join(title_parts),
    }
    return render(request, 'frontend/archive.html', context)

def search_suggestions(request):
    """AJAX endpoint for search auto-suggestions."""
    from django.http import JsonResponse
    from django.db.models import Q

    query = request.GET.get('q', '').strip()

    if not query or len(query) < 2:
        return JsonResponse({'suggestions': []})

    # Search articles
    articles = Article.objects.filter(
        status='published'
    ).filter(
        Q(title__icontains=query)
    ).order_by('-published_at')[:5]

    # Search categories
    from categories.models import Category
    categories = Category.objects.filter(
        is_active=True,
        name__icontains=query
    )[:3]

    # Search tags
    tags = Tag.objects.filter(name__icontains=query)[:3]

    suggestions = {
        'articles': [
            {
                'title': a.title,
                'url': a.get_absolute_url(),
                'category': a.category.name,
                'image': a.featured_image.url if a.featured_image else '',
            } for a in articles
        ],
        'categories': [
            {
                'name': c.name,
                'url': c.get_absolute_url(),
                'color': c.color,
            } for c in categories
        ],
        'tags': [
            {
                'name': t.name,
                'url': f'/tag/{t.slug}/',
            } for t in tags
        ],
    }

    return JsonResponse({'suggestions': suggestions})