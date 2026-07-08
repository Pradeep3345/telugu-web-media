"""
Dashboard views - Main admin panel with analytics.
"""

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Count, Sum, Q
from django.utils import timezone
from datetime import timedelta
import json

from accounts.decorators import reporter_required
from accounts.models import ActivityLog
from news.models import Article, BreakingNews, ArticleView
from categories.models import Category
from advertisements.models import Advertisement
from gallery.models import PhotoGallery, VideoGallery
from pages.models import ContactMessage, NewsletterSubscriber


@login_required(login_url='accounts:login')
@reporter_required
def dashboard_index(request):
    """
    Main dashboard with analytics and overview.
    """
    user = request.user
    is_admin = user.profile.is_editor  # Super admin or editor

    # Date ranges
    now = timezone.now()
    today = now.date()
    last_7_days = now - timedelta(days=7)
    last_30_days = now - timedelta(days=30)

    # ============================================================
    # STATISTICS CARDS
    # ============================================================

    if is_admin:
        # Admin sees all stats
        articles_qs = Article.objects.all()
    else:
        # Reporter sees only own articles
        articles_qs = Article.objects.filter(author=user)

    stats = {
        'total_articles': articles_qs.count(),
        'published_articles': articles_qs.filter(status='published').count(),
        'draft_articles': articles_qs.filter(status='draft').count(),
        'today_articles': articles_qs.filter(
            published_at__date=today,
            status='published'
        ).count(),
        'total_views': articles_qs.aggregate(total=Sum('view_count'))['total'] or 0,
        'this_week_articles': articles_qs.filter(
            created_at__gte=last_7_days
        ).count(),
        'breaking_news_count': BreakingNews.objects.filter(is_active=True).count() if is_admin else 0,
        'featured_articles': articles_qs.filter(is_featured=True, status='published').count(),
    }

    # Admin-only stats
    if is_admin:
        stats.update({
            'total_categories': Category.objects.filter(is_active=True).count(),
            'total_users': User.objects.filter(is_active=True).count(),
            'total_ads': Advertisement.objects.filter(is_active=True).count(),
            'total_galleries': PhotoGallery.objects.filter(is_published=True).count(),
            'total_videos': VideoGallery.objects.filter(is_published=True).count(),
            'unread_messages': ContactMessage.objects.filter(is_read=False).count(),
            'newsletter_subscribers': NewsletterSubscriber.objects.filter(is_active=True).count(),
        })

    # ============================================================
    # CHART 1: Articles Published in Last 30 Days
    # ============================================================
    chart_dates = []
    chart_counts = []

    for i in range(29, -1, -1):
        date = today - timedelta(days=i)
        count = articles_qs.filter(
            published_at__date=date,
            status='published'
        ).count()
        chart_dates.append(date.strftime('%b %d'))
        chart_counts.append(count)

    articles_chart_data = {
        'labels': chart_dates,
        'data': chart_counts,
    }

    # ============================================================
    # CHART 2: Articles by Category (Donut)
    # ============================================================
    category_data = Category.objects.filter(
        is_active=True
    ).annotate(
        published_count=Count('articles', filter=Q(articles__status='published'))
    ).filter(published_count__gt=0).order_by('-published_count')[:8]

    category_chart_data = {
        'labels': [cat.name for cat in category_data],
        'data': [cat.published_count for cat in category_data],
        'colors': [cat.color for cat in category_data],
    }

    # ============================================================
    # CHART 3: Article Views in Last 7 Days
    # ============================================================
    views_dates = []
    views_counts = []

    for i in range(6, -1, -1):
        date = today - timedelta(days=i)
        count = ArticleView.objects.filter(
            created_at__date=date
        ).count()
        views_dates.append(date.strftime('%a'))
        views_counts.append(count)

    views_chart_data = {
        'labels': views_dates,
        'data': views_counts,
    }

    # ============================================================
    # RECENT ARTICLES
    # ============================================================
    recent_articles = articles_qs.select_related(
        'category', 'author'
    ).order_by('-created_at')[:5]

    # ============================================================
    # TOP PERFORMING ARTICLES (Most Viewed)
    # ============================================================
    top_articles = articles_qs.filter(
        status='published'
    ).order_by('-view_count')[:5]

    # ============================================================
    # TOP AUTHORS (Admin only)
    # ============================================================
    top_authors = []
    if is_admin:
        top_authors = User.objects.filter(
            articles__status='published'
        ).annotate(
            published_count=Count('articles', filter=Q(articles__status='published')),
            total_views=Sum('articles__view_count')
        ).order_by('-published_count')[:5]

    # ============================================================
    # RECENT ACTIVITY LOGS (Admin only)
    # ============================================================
    recent_activities = []
    if is_admin:
        recent_activities = ActivityLog.objects.select_related(
            'user'
        ).order_by('-created_at')[:8]

    # ============================================================
    # CONTEXT
    # ============================================================
    context = {
        'page_title': 'Dashboard',
        'stats': stats,
        'is_admin': is_admin,

        # Charts (converted to JSON for JavaScript)
        'articles_chart_data': json.dumps(articles_chart_data),
        'category_chart_data': json.dumps(category_chart_data),
        'views_chart_data': json.dumps(views_chart_data),

        # Tables/Lists
        'recent_articles': recent_articles,
        'top_articles': top_articles,
        'top_authors': top_authors,
        'recent_activities': recent_activities,
    }

    return render(request, 'dashboard/index.html', context)

from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.contrib import messages
from django.shortcuts import redirect
from django.views.decorators.http import require_POST
from accounts.decorators import admin_required


@login_required(login_url='accounts:login')
@admin_required
@require_POST
def clear_cache_view(request):
    """Clear entire site cache."""
    cache.clear()
    messages.success(request, "✅ Cache cleared successfully! Pages will load fresh data.")
    return redirect('dashboard:index')