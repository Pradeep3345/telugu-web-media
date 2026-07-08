"""
Custom decorators - simplified for single role system.
All logged-in users have full access.
"""

from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth import logout


def admin_required(view_func):
    """
    Allow access to any authenticated user.
    All users have full admin privileges.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')

        if not request.user.is_active:
            logout(request)
            messages.error(request, "Your account is inactive.")
            return redirect('accounts:login')

        return view_func(request, *args, **kwargs)

    return wrapper


# Keep old decorator names as aliases for backward compatibility
super_admin_required = admin_required
editor_required = admin_required
reporter_required = admin_required