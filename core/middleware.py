"""
Custom middleware for adding cache headers.
"""


class CacheControlMiddleware:
    """
    Add cache control headers to static-like resources.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # Cache static media files for 1 year
        if request.path.startswith('/static/') or request.path.startswith('/media/'):
            response['Cache-Control'] = 'public, max-age=31536000, immutable'
        # Cache HTML pages for 5 minutes
        elif response.get('Content-Type', '').startswith('text/html'):
            if not request.user.is_authenticated:
                response.setdefault('Cache-Control', 'public, max-age=300')

        return response