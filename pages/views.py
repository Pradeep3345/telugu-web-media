"""
Pages views - Static pages, Contact form, Newsletter.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt

from accounts.decorators import editor_required, super_admin_required
from accounts.utils import log_activity
from .models import StaticPage, ContactMessage, NewsletterSubscriber
from .forms import StaticPageForm, ContactForm


# ============================================================
# FRONTEND - Static Pages
# ============================================================

def page_detail(request, slug):
    """Display a static page."""
    page = get_object_or_404(StaticPage, slug=slug, is_published=True)

    context = {
        'page': page,
        'page_title': page.meta_title or page.title,
        'meta_description': page.meta_description,
    }
    return render(request, 'frontend/page_detail.html', context)


# ============================================================
# FRONTEND - Contact Form
# ============================================================

def contact_view(request):
    """Contact form page."""
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request,
                "ధన్యవాదాలు! మీ సందేశం పంపబడింది. మేము త్వరలో మిమ్మల్ని సంప్రదిస్తాము.")
            return redirect('pages:contact')
        else:
            messages.error(request, "దయచేసి అన్ని వివరాలు సరిగ్గా నింపండి.")
    else:
        form = ContactForm()

    context = {
        'form': form,
        'page_title': 'మమ్మల్ని సంప్రదించండి',
    }
    return render(request, 'frontend/contact.html', context)


# ============================================================
# FRONTEND - Newsletter Subscribe (AJAX)
# ============================================================

@require_POST
@csrf_exempt
def newsletter_subscribe(request):
    """Newsletter subscription endpoint."""
    email = request.POST.get('email', '').strip()
    name = request.POST.get('name', '').strip()

    if not email:
        return JsonResponse({
            'success': False,
            'message': 'ఇమెయిల్ ఇవ్వండి'
        })

    # Check if already subscribed
    if NewsletterSubscriber.objects.filter(email=email).exists():
        return JsonResponse({
            'success': False,
            'message': 'మీరు ఇప్పటికే subscribe అయ్యారు'
        })

    NewsletterSubscriber.objects.create(email=email, name=name)
    return JsonResponse({
        'success': True,
        'message': 'ధన్యవాదాలు! మీరు successfully subscribe అయ్యారు'
    })


# ============================================================
# DASHBOARD - Static Pages
# ============================================================

@login_required(login_url='accounts:login')
@super_admin_required
def dashboard_page_list(request):
    """Dashboard: List static pages."""
    pages = StaticPage.objects.all().order_by('order', 'title')

    context = {
        'page_title': 'Static Pages',
        'pages': pages,
    }
    return render(request, 'dashboard/pages/page_list.html', context)


@login_required(login_url='accounts:login')
@super_admin_required
def dashboard_page_create(request):
    """Create static page."""
    if request.method == 'POST':
        form = StaticPageForm(request.POST)
        if form.is_valid():
            page = form.save()
            log_activity(request.user, 'create', f"Created page: {page.title}", request)
            messages.success(request, f"Page '{page.title}' created!")
            return redirect('pages:dashboard_page_list')
    else:
        form = StaticPageForm()

    context = {
        'page_title': 'New Page',
        'form': form,
        'is_edit': False,
    }
    return render(request, 'dashboard/pages/page_form.html', context)


@login_required(login_url='accounts:login')
@super_admin_required
def dashboard_page_edit(request, page_id):
    """Edit static page."""
    page = get_object_or_404(StaticPage, id=page_id)

    if request.method == 'POST':
        form = StaticPageForm(request.POST, instance=page)
        if form.is_valid():
            page = form.save()
            messages.success(request, f"Page updated!")
            return redirect('pages:dashboard_page_list')
    else:
        form = StaticPageForm(instance=page)

    context = {
        'page_title': f'Edit: {page.title}',
        'form': form,
        'page_obj': page,
        'is_edit': True,
    }
    return render(request, 'dashboard/pages/page_form.html', context)


@login_required(login_url='accounts:login')
@super_admin_required
@require_POST
def dashboard_page_delete(request, page_id):
    """Delete static page."""
    page = get_object_or_404(StaticPage, id=page_id)
    title = page.title
    page.delete()
    messages.success(request, f"Page '{title}' deleted!")
    return redirect('pages:dashboard_page_list')


# ============================================================
# DASHBOARD - Contact Messages
# ============================================================

@login_required(login_url='accounts:login')
@super_admin_required
def dashboard_message_list(request):
    """Dashboard: View contact messages."""
    messages_list = ContactMessage.objects.all().order_by('-created_at')

    # Filter
    status_filter = request.GET.get('status', '')
    if status_filter == 'unread':
        messages_list = messages_list.filter(is_read=False)
    elif status_filter == 'read':
        messages_list = messages_list.filter(is_read=True)
    elif status_filter == 'replied':
        messages_list = messages_list.filter(is_replied=True)

    paginator = Paginator(messages_list, 20)
    page = request.GET.get('page')
    messages_page = paginator.get_page(page)

    unread_count = ContactMessage.objects.filter(is_read=False).count()

    context = {
        'page_title': 'Contact Messages',
        'messages_list': messages_page,
        'status_filter': status_filter,
        'unread_count': unread_count,
        'total_count': paginator.count,
    }
    return render(request, 'dashboard/pages/message_list.html', context)


@login_required(login_url='accounts:login')
@super_admin_required
def dashboard_message_detail(request, message_id):
    """View single message."""
    message = get_object_or_404(ContactMessage, id=message_id)

    # Mark as read
    if not message.is_read:
        message.is_read = True
        message.save()

    if request.method == 'POST':
        message.admin_notes = request.POST.get('admin_notes', '')
        message.is_replied = 'mark_replied' in request.POST
        message.save()
        messages.success(request, "Updated!")
        return redirect('pages:dashboard_message_list')

    context = {
        'page_title': f'Message from {message.name}',
        'message': message,
    }
    return render(request, 'dashboard/pages/message_detail.html', context)


@login_required(login_url='accounts:login')
@super_admin_required
@require_POST
def dashboard_message_delete(request, message_id):
    """Delete a message."""
    message = get_object_or_404(ContactMessage, id=message_id)
    message.delete()
    messages.success(request, "Message deleted!")
    return redirect('pages:dashboard_message_list')


# ============================================================
# DASHBOARD - Newsletter Subscribers
# ============================================================

@login_required(login_url='accounts:login')
@super_admin_required
def dashboard_newsletter_list(request):
    """Dashboard: View newsletter subscribers."""
    subscribers = NewsletterSubscriber.objects.all().order_by('-created_at')

    paginator = Paginator(subscribers, 30)
    page = request.GET.get('page')
    subscribers_page = paginator.get_page(page)

    context = {
        'page_title': 'Newsletter Subscribers',
        'subscribers': subscribers_page,
        'total_count': paginator.count,
        'active_count': NewsletterSubscriber.objects.filter(is_active=True).count(),
    }
    return render(request, 'dashboard/pages/newsletter_list.html', context)


@login_required(login_url='accounts:login')
@super_admin_required
@require_POST
def dashboard_newsletter_delete(request, sub_id):
    """Delete subscriber."""
    sub = get_object_or_404(NewsletterSubscriber, id=sub_id)
    sub.delete()
    messages.success(request, "Subscriber removed!")
    return redirect('pages:dashboard_newsletter_list')