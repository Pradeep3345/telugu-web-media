"""
Authentication views for the admin dashboard.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.views import (
    PasswordResetView,
    PasswordResetDoneView,
    PasswordResetConfirmView,
    PasswordResetCompleteView,
)
from django.contrib import messages
from django.urls import reverse_lazy
from django.core.paginator import Paginator
from django.db.models import Q

from .forms import (
    CustomLoginForm,
    UserCreateForm,
    UserUpdateForm,
    ProfileUpdateForm,
    CustomPasswordChangeForm,
    CustomPasswordResetForm,
    CustomSetPasswordForm,
)
from .models import UserProfile, ActivityLog
from .decorators import super_admin_required, reporter_required
from .utils import log_activity


def login_view(request):
    """
    Custom branded login page for admin/staff.
    """
    # If already logged in, check if user has valid profile
    if request.user.is_authenticated:
        return redirect('dashboard:index')

    if request.method == 'POST':
        form = CustomLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()

            # Ensure user is active
            if not user.is_active:
                messages.error(request, "Your account is inactive.")
                return redirect('accounts:login')

            # Ensure profile exists
            try:
                profile = user.profile
            except UserProfile.DoesNotExist:
                profile = UserProfile.objects.create(
                    user=user,
                    full_name=user.get_full_name() or user.username,
                    designation='Admin'
                )

            # Login the user
            login(request, user)

            # Handle "Remember Me"
            if not form.cleaned_data.get('remember_me'):
                request.session.set_expiry(0)  # Expires when browser closes
            else:
                request.session.set_expiry(60 * 60 * 24 * 30)  # 30 days

            # Log activity
            log_activity(
                user=user,
                action='login',
                description=f"User '{user.username}' logged in successfully",
                request=request
            )

            messages.success(request, f"Welcome back, {profile.full_name}!")

            # Redirect to next page or dashboard
            next_url = request.GET.get('next', 'dashboard:index')
            return redirect(next_url)
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = CustomLoginForm()

    return render(request, 'accounts/login.html', {'form': form})


@login_required(login_url='accounts:login')
def logout_view(request):
    """Logout user and redirect to login page."""
    username = request.user.username

    # Log activity before logout
    log_activity(
        user=request.user,
        action='logout',
        description=f"User '{username}' logged out",
        request=request
    )

    logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect('accounts:login')


@login_required(login_url='accounts:login')
@reporter_required
def profile_view(request):
    """View and edit own profile."""
    profile = request.user.profile

    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            log_activity(
                user=request.user,
                action='update',
                description="Updated own profile",
                request=request
            )
            messages.success(request, "Profile updated successfully!")
            return redirect('accounts:profile')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = ProfileUpdateForm(instance=profile)

    context = {
        'form': form,
        'profile': profile,
        'page_title': 'My Profile',
    }
    return render(request, 'accounts/profile.html', context)


@login_required(login_url='accounts:login')
@reporter_required
def change_password_view(request):
    """Change own password."""
    if request.method == 'POST':
        form = CustomPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Keep user logged in
            log_activity(
                user=request.user,
                action='update',
                description="Changed password",
                request=request
            )
            messages.success(request, "Password changed successfully!")
            return redirect('accounts:profile')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = CustomPasswordChangeForm(request.user)

    context = {
        'form': form,
        'page_title': 'Change Password',
    }
    return render(request, 'accounts/change_password.html', context)


# ============================================================
# USER MANAGEMENT (Super Admin Only)
# ============================================================

@login_required(login_url='accounts:login')
@super_admin_required
def user_list_view(request):
    """List all users."""
    search_query = request.GET.get('q', '')

    users = User.objects.select_related('profile').all().order_by('-date_joined')

    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(profile__full_name__icontains=search_query)
        )

    paginator = Paginator(users, 20)
    page = request.GET.get('page')
    users_page = paginator.get_page(page)

    context = {
        'users': users_page,
        'search_query': search_query,
        'page_title': 'User Management',
    }
    return render(request, 'accounts/user_list.html', context)


@login_required(login_url='accounts:login')
@super_admin_required
def user_create_view(request):
    """Create a new user (Super Admin only)."""
    if request.method == 'POST':
        form = UserCreateForm(request.POST)
        if form.is_valid():
            user = form.save()
            log_activity(
                user=request.user,
                action='create',
                description=f"Created new user: {user.username} ({form.cleaned_data['role']})",
                request=request
            )
            messages.success(request, f"User '{user.username}' created successfully!")
            return redirect('accounts:user_list')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = UserCreateForm()

    context = {
        'form': form,
        'page_title': 'Create New User',
    }
    return render(request, 'accounts/user_form.html', context)


@login_required(login_url='accounts:login')
@super_admin_required
def user_update_view(request, user_id):
    """Update existing user (Super Admin only)."""
    user_obj = get_object_or_404(User, id=user_id)

    if request.method == 'POST':
        form = UserUpdateForm(request.POST, instance=user_obj)
        if form.is_valid():
            form.save()
            log_activity(
                user=request.user,
                action='update',
                description=f"Updated user: {user_obj.username}",
                request=request
            )
            messages.success(request, f"User '{user_obj.username}' updated successfully!")
            return redirect('accounts:user_list')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = UserUpdateForm(instance=user_obj)

    context = {
        'form': form,
        'user_obj': user_obj,
        'page_title': f'Edit User: {user_obj.username}',
        'is_edit': True,
    }
    return render(request, 'accounts/user_form.html', context)


@login_required(login_url='accounts:login')
@super_admin_required
def user_delete_view(request, user_id):
    """Delete a user (Super Admin only). Cannot delete self."""
    user_obj = get_object_or_404(User, id=user_id)

    if user_obj == request.user:
        messages.error(request, "You cannot delete your own account!")
        return redirect('accounts:user_list')

    if request.method == 'POST':
        username = user_obj.username
        user_obj.delete()
        log_activity(
            user=request.user,
            action='delete',
            description=f"Deleted user: {username}",
            request=request
        )
        messages.success(request, f"User '{username}' deleted successfully!")
        return redirect('accounts:user_list')

    context = {
        'user_obj': user_obj,
        'page_title': f'Delete User: {user_obj.username}',
    }
    return render(request, 'accounts/user_confirm_delete.html', context)


# ============================================================
# ACTIVITY LOGS (Super Admin Only)
# ============================================================

@login_required(login_url='accounts:login')
@super_admin_required
def activity_log_view(request):
    """View all activity logs."""
    search_query = request.GET.get('q', '')
    action_filter = request.GET.get('action', '')

    logs = ActivityLog.objects.select_related('user').all()

    if search_query:
        logs = logs.filter(
            Q(user__username__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    if action_filter:
        logs = logs.filter(action=action_filter)

    paginator = Paginator(logs, 50)
    page = request.GET.get('page')
    logs_page = paginator.get_page(page)

    context = {
        'logs': logs_page,
        'search_query': search_query,
        'action_filter': action_filter,
        'action_choices': ActivityLog.ACTION_CHOICES,
        'page_title': 'Activity Logs',
    }
    return render(request, 'accounts/activity_logs.html', context)


# ============================================================
# PASSWORD RESET VIEWS
# ============================================================

class CustomPasswordResetView(PasswordResetView):
    """Custom branded password reset view."""
    template_name = 'accounts/password_reset.html'
    email_template_name = 'accounts/password_reset_email.html'
    subject_template_name = 'accounts/password_reset_subject.txt'
    form_class = CustomPasswordResetForm
    success_url = reverse_lazy('accounts:password_reset_done')


class CustomPasswordResetDoneView(PasswordResetDoneView):
    template_name = 'accounts/password_reset_done.html'


class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = 'accounts/password_reset_confirm.html'
    form_class = CustomSetPasswordForm
    success_url = reverse_lazy('accounts:password_reset_complete')


class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = 'accounts/password_reset_complete.html'