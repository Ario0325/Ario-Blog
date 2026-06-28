from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Count, Q
from .models import Category
from Blog_Module.models import Post, Tag


def category_list(request):
    categories = Category.objects.filter(is_active=True, parent=None).annotate(
        post_count=Count('posts', filter=Q(posts__status='published'))
    )
    all_categories = Category.objects.filter(is_active=True).annotate(
        post_count=Count('posts', filter=Q(posts__status='published'))
    )
    tags = Tag.objects.all()[:15]

    return render(request, 'Category_Module/category_list.html', {
        'categories': categories,
        'all_categories': all_categories,
        'tags': tags,
    })


def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)
    posts_list = Post.objects.filter(
        category=category, status='published'
    ).select_related('author', 'category')

    paginator = Paginator(posts_list, 6)
    page_number = request.GET.get('page')
    posts = paginator.get_page(page_number)

    subcategories = category.children.filter(is_active=True)
    all_categories = Category.objects.filter(is_active=True).annotate(
        post_count=Count('posts', filter=Q(posts__status='published'))
    )
    tags = Tag.objects.all()[:15]
    recent_posts = Post.objects.filter(status='published').select_related('author')[:5]

    return render(request, 'Category_Module/category_detail.html', {
        'category': category,
        'posts': posts,
        'subcategories': subcategories,
        'all_categories': all_categories,
        'tags': tags,
        'recent_posts': recent_posts,
    })
