"""
Utility functions for accounts app.
"""


def get_client_ip(request):
    """
    Extract real client IP address from request.
    Handles cases where the app is behind a proxy.
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def get_user_agent(request):
    """Get user agent (browser info) from request."""
    return request.META.get('HTTP_USER_AGENT', '')[:500]


def log_activity(user, action, description, request=None):
    """
    Log a user activity.
    """
    from .models import ActivityLog

    ip_address = None
    user_agent = ''

    if request:
        ip_address = get_client_ip(request)
        user_agent = get_user_agent(request)

    try:
        ActivityLog.objects.create(
            user=user,
            action=action,
            description=description,
            ip_address=ip_address,
            user_agent=user_agent,
        )
    except Exception as e:
        print(f"Failed to log activity: {e}")