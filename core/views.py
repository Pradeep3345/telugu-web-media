"""
Core views - Error handlers and utility views.
"""

from django.shortcuts import render


def error_404(request, exception):
    """Custom 404 error page."""
    return render(request, 'errors/404.html', status=404)


def error_500(request):
    """Custom 500 error page."""
    return render(request, 'errors/500.html', status=500)

"""
Core views - Error handlers and SEO views.
"""

from django.shortcuts import render
from django.http import HttpResponse


def error_404(request, exception):
    """Custom 404 error page."""
    return render(request, 'errors/404.html', status=404)


def error_500(request):
    """Custom 500 error page."""
    return render(request, 'errors/500.html', status=500)


def robots_txt(request):
    """
    robots.txt - tells search engines what to crawl.
    """
    domain = request.get_host()
    protocol = 'https' if request.is_secure() else 'http'

    lines = [
        "User-Agent: *",
        "Allow: /",
        "Disallow: /dashboard/",
        "Disallow: /accounts/",
        "Disallow: /django-admin/",
        "Disallow: /ckeditor5/",
        "",
        "# Google News",
        "User-Agent: Googlebot-News",
        "Allow: /",
        "",
        f"Sitemap: {protocol}://{domain}/sitemap.xml",
        f"Sitemap: {protocol}://{domain}/sitemap-news.xml",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain")