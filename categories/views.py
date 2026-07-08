"""
Category, SubCategory, District, and Tag management views.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from accounts.decorators import editor_required
from accounts.utils import log_activity
from .models import Category, SubCategory, District
from .forms import CategoryForm, SubCategoryForm, DistrictForm
from news.models import Tag


# ============================================================
# CATEGORY MANAGEMENT
# ============================================================

@login_required(login_url='accounts:login')
@editor_required
def category_list(request):
    """List all categories with article counts."""
    categories = Category.objects.annotate(
        total_articles=Count('articles'),
        published_articles=Count('articles', filter=Q(articles__status='published'))
    ).order_by('order', 'name')

    # Search
    search_query = request.GET.get('q', '').strip()
    if search_query:
        categories = categories.filter(
            Q(name__icontains=search_query) |
            Q(name_english__icontains=search_query)
        )

    # Status filter
    status_filter = request.GET.get('status', '')
    if status_filter == 'active':
        categories = categories.filter(is_active=True)
    elif status_filter == 'inactive':
        categories = categories.filter(is_active=False)

    context = {
        'page_title': 'Categories',
        'categories': categories,
        'search_query': search_query,
        'status_filter': status_filter,
        'total_count': categories.count(),
    }
    return render(request, 'dashboard/categories/list.html', context)


@login_required(login_url='accounts:login')
@editor_required
def category_create(request):
    """Create a new category."""
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            category = form.save()
            log_activity(
                user=request.user,
                action='create',
                description=f"Created category: {category.name}",
                request=request
            )
            messages.success(request, f"Category '{category.name}' created!")
            return redirect('categories:category_list')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        # Auto-set next order
        next_order = (Category.objects.order_by('-order').first().order + 1) \
            if Category.objects.exists() else 1
        form = CategoryForm(initial={'order': next_order, 'color': '#dc3545'})

    context = {
        'page_title': 'New Category',
        'form': form,
        'is_edit': False,
    }
    return render(request, 'dashboard/categories/form.html', context)


@login_required(login_url='accounts:login')
@editor_required
def category_edit(request, category_id):
    """Edit an existing category."""
    category = get_object_or_404(Category, id=category_id)

    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            category = form.save()
            log_activity(
                user=request.user,
                action='update',
                description=f"Updated category: {category.name}",
                request=request
            )
            messages.success(request, f"Category '{category.name}' updated!")
            return redirect('categories:category_list')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = CategoryForm(instance=category)

    context = {
        'page_title': f'Edit: {category.name}',
        'form': form,
        'category': category,
        'is_edit': True,
    }
    return render(request, 'dashboard/categories/form.html', context)


@login_required(login_url='accounts:login')
@editor_required
def category_delete(request, category_id):
    """Delete a category."""
    category = get_object_or_404(Category, id=category_id)

    # Check article count
    article_count = category.articles.count()

    if request.method == 'POST':
        if article_count > 0 and not request.POST.get('confirm_force'):
            messages.error(
                request,
                f"Cannot delete '{category.name}' — it has {article_count} article(s). "
                "Please reassign or delete the articles first."
            )
            return redirect('categories:category_list')

        name = category.name
        category.delete()
        log_activity(
            user=request.user,
            action='delete',
            description=f"Deleted category: {name}",
            request=request
        )
        messages.success(request, f"Category '{name}' deleted!")
        return redirect('categories:category_list')

    context = {
        'page_title': 'Delete Category',
        'category': category,
        'article_count': article_count,
    }
    return render(request, 'dashboard/categories/delete.html', context)


@login_required(login_url='accounts:login')
@editor_required
@require_POST
def category_toggle(request, category_id):
    """Toggle category active/show_in_menu/show_on_homepage via AJAX."""
    category = get_object_or_404(Category, id=category_id)

    field = request.POST.get('field')
    if field not in ['is_active', 'show_in_menu', 'show_on_homepage']:
        return JsonResponse({'success': False, 'message': 'Invalid field'}, status=400)

    current = getattr(category, field)
    setattr(category, field, not current)
    category.save(update_fields=[field])

    return JsonResponse({
        'success': True,
        'new_value': getattr(category, field),
    })


@login_required(login_url='accounts:login')
@editor_required
@require_POST
def category_reorder(request):
    """Update category order via drag-and-drop (AJAX)."""
    try:
        import json
        order_data = json.loads(request.body)

        for idx, category_id in enumerate(order_data.get('order', [])):
            Category.objects.filter(id=category_id).update(order=idx + 1)

        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=400)


# ============================================================
# SUBCATEGORY MANAGEMENT
# ============================================================

@login_required(login_url='accounts:login')
@editor_required
def subcategory_list(request):
    """List all sub-categories grouped by parent category."""
    subcategories = SubCategory.objects.select_related('category').annotate(
        article_count=Count('articles')
    ).order_by('category__order', 'order')

    # Filter by category
    category_filter = request.GET.get('category', '')
    if category_filter:
        subcategories = subcategories.filter(category_id=category_filter)

    # Search
    search_query = request.GET.get('q', '').strip()
    if search_query:
        subcategories = subcategories.filter(
            Q(name__icontains=search_query) |
            Q(name_english__icontains=search_query)
        )

    categories = Category.objects.filter(is_active=True).order_by('order')

    context = {
        'page_title': 'Sub-Categories',
        'subcategories': subcategories,
        'categories': categories,
        'category_filter': category_filter,
        'search_query': search_query,
        'total_count': subcategories.count(),
    }
    return render(request, 'dashboard/categories/subcategory_list.html', context)


@login_required(login_url='accounts:login')
@editor_required
def subcategory_create(request):
    """Create a new sub-category."""
    if request.method == 'POST':
        form = SubCategoryForm(request.POST)
        if form.is_valid():
            sub = form.save()
            log_activity(
                user=request.user,
                action='create',
                description=f"Created sub-category: {sub.name}",
                request=request
            )
            messages.success(request, f"Sub-category '{sub.name}' created!")
            return redirect('categories:subcategory_list')
    else:
        form = SubCategoryForm()

    context = {
        'page_title': 'New Sub-Category',
        'form': form,
        'is_edit': False,
    }
    return render(request, 'dashboard/categories/subcategory_form.html', context)


@login_required(login_url='accounts:login')
@editor_required
def subcategory_edit(request, sub_id):
    """Edit a sub-category."""
    sub = get_object_or_404(SubCategory, id=sub_id)

    if request.method == 'POST':
        form = SubCategoryForm(request.POST, instance=sub)
        if form.is_valid():
            sub = form.save()
            log_activity(
                user=request.user,
                action='update',
                description=f"Updated sub-category: {sub.name}",
                request=request
            )
            messages.success(request, f"Sub-category '{sub.name}' updated!")
            return redirect('categories:subcategory_list')
    else:
        form = SubCategoryForm(instance=sub)

    context = {
        'page_title': f'Edit: {sub.name}',
        'form': form,
        'subcategory': sub,
        'is_edit': True,
    }
    return render(request, 'dashboard/categories/subcategory_form.html', context)


@login_required(login_url='accounts:login')
@editor_required
@require_POST
def subcategory_delete(request, sub_id):
    """Delete a sub-category."""
    sub = get_object_or_404(SubCategory, id=sub_id)
    name = sub.name
    sub.delete()
    log_activity(request.user, 'delete', f"Deleted sub-category: {name}", request)
    messages.success(request, f"Sub-category '{name}' deleted!")
    return redirect('categories:subcategory_list')


# ============================================================
# DISTRICT MANAGEMENT
# ============================================================

@login_required(login_url='accounts:login')
@editor_required
def district_list(request):
    """List all districts grouped by state."""
    districts = District.objects.annotate(
        article_count=Count('articles')
    ).order_by('state', 'name')

    # Filter by state
    state_filter = request.GET.get('state', '')
    if state_filter:
        districts = districts.filter(state=state_filter)

    # Search
    search_query = request.GET.get('q', '').strip()
    if search_query:
        districts = districts.filter(
            Q(name__icontains=search_query) |
            Q(name_english__icontains=search_query)
        )

    context = {
        'page_title': 'Districts',
        'districts': districts,
        'state_filter': state_filter,
        'search_query': search_query,
        'state_choices': District.STATE_CHOICES,
        'total_count': districts.count(),
    }
    return render(request, 'dashboard/categories/district_list.html', context)


@login_required(login_url='accounts:login')
@editor_required
def district_create(request):
    """Create a new district."""
    if request.method == 'POST':
        form = DistrictForm(request.POST)
        if form.is_valid():
            district = form.save()
            log_activity(request.user, 'create', f"Created district: {district.name}", request)
            messages.success(request, f"District '{district.name}' created!")
            return redirect('categories:district_list')
    else:
        form = DistrictForm()

    context = {
        'page_title': 'New District',
        'form': form,
        'is_edit': False,
    }
    return render(request, 'dashboard/categories/district_form.html', context)


@login_required(login_url='accounts:login')
@editor_required
def district_edit(request, district_id):
    """Edit a district."""
    district = get_object_or_404(District, id=district_id)

    if request.method == 'POST':
        form = DistrictForm(request.POST, instance=district)
        if form.is_valid():
            form.save()
            log_activity(request.user, 'update', f"Updated district: {district.name}", request)
            messages.success(request, f"District '{district.name}' updated!")
            return redirect('categories:district_list')
    else:
        form = DistrictForm(instance=district)

    context = {
        'page_title': f'Edit: {district.name}',
        'form': form,
        'district': district,
        'is_edit': True,
    }
    return render(request, 'dashboard/categories/district_form.html', context)


@login_required(login_url='accounts:login')
@editor_required
@require_POST
def district_delete(request, district_id):
    """Delete a district."""
    district = get_object_or_404(District, id=district_id)
    name = district.name
    district.delete()
    log_activity(request.user, 'delete', f"Deleted district: {name}", request)
    messages.success(request, f"District '{name}' deleted!")
    return redirect('categories:district_list')


# ============================================================
# TAG MANAGEMENT
# ============================================================

@login_required(login_url='accounts:login')
@editor_required
def tag_list(request):
    """List all tags."""
    tags = Tag.objects.annotate(
        article_count=Count('articles')
    ).order_by('-article_count', 'name')

    # Search
    search_query = request.GET.get('q', '').strip()
    if search_query:
        tags = tags.filter(name__icontains=search_query)

    # Pagination
    paginator = Paginator(tags, 50)
    page = request.GET.get('page')
    tags_page = paginator.get_page(page)

    context = {
        'page_title': 'Tags',
        'tags': tags_page,
        'search_query': search_query,
        'total_count': paginator.count,
    }
    return render(request, 'dashboard/categories/tag_list.html', context)


@login_required(login_url='accounts:login')
@editor_required
def tag_edit(request, tag_id):
    """Edit a tag (just the name)."""
    tag = get_object_or_404(Tag, id=tag_id)

    if request.method == 'POST':
        new_name = request.POST.get('name', '').strip()
        if new_name:
            tag.name = new_name
            tag.slug = ''  # Will regenerate on save
            tag.save()
            log_activity(request.user, 'update', f"Updated tag: {new_name}", request)
            messages.success(request, f"Tag updated to '{new_name}'!")
            return redirect('categories:tag_list')
        else:
            messages.error(request, "Tag name cannot be empty.")

    context = {
        'page_title': 'Edit Tag',
        'tag': tag,
    }
    return render(request, 'dashboard/categories/tag_form.html', context)


@login_required(login_url='accounts:login')
@editor_required
@require_POST
def tag_delete(request, tag_id):
    """Delete a tag."""
    tag = get_object_or_404(Tag, id=tag_id)
    name = tag.name
    tag.delete()
    log_activity(request.user, 'delete', f"Deleted tag: {name}", request)
    messages.success(request, f"Tag '{name}' deleted!")
    return redirect('categories:tag_list')


@login_required(login_url='accounts:login')
@editor_required
@require_POST
def tag_bulk_delete(request):
    """Delete unused tags (with zero articles)."""
    unused_tags = Tag.objects.annotate(
        count=Count('articles')
    ).filter(count=0)

    count = unused_tags.count()
    unused_tags.delete()

    log_activity(request.user, 'delete', f"Bulk deleted {count} unused tags", request)
    messages.success(request, f"Deleted {count} unused tag(s)!")
    return redirect('categories:tag_list')