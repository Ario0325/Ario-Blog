from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.db.models import Q, F, Count, Prefetch
from django.contrib import messages
from .models import Post, Tag, Comment
from .forms import CommentForm
from Category_Module.models import Category


def blog_list(request):
    posts_list = Post.objects.filter(status='published').select_related('author', 'category')
    paginator = Paginator(posts_list, 6)
    page = request.GET.get('page')
    posts = paginator.get_page(page)

    categories = Category.objects.filter(is_active=True).annotate(
        post_count=Count('posts', filter=Q(posts__status='published'))
    )
    tags = Tag.objects.all()[:15]
    popular_posts = Post.objects.filter(status='published').select_related('category').order_by('-views_count')[:4]

    return render(request, 'Blog_Module/blog_list.html', {
        'posts': posts,
        'categories': categories,
        'tags': tags,
        'popular_posts': popular_posts,
    })


def post_detail(request, slug):
    post = get_object_or_404(
        Post.objects.select_related('author__profile', 'category').prefetch_related('tags'),
        slug=slug, status='published'
    )
    Post.objects.filter(pk=post.pk).update(views_count=F('views_count') + 1)
    post.refresh_from_db(fields=['views_count'])

    comments = post.comments.filter(is_approved=True, parent=None).select_related('user').prefetch_related(
        Prefetch('replies', queryset=Comment.objects.filter(is_approved=True).select_related('user'))
    )
    related_posts = Post.objects.filter(
        category=post.category, status='published'
    ).exclude(id=post.id).select_related('category')[:3]

    categories = Category.objects.filter(is_active=True).annotate(
        post_count=Count('posts', filter=Q(posts__status='published'))
    )
    tags = Tag.objects.all()[:15]
    comment_form = CommentForm()

    return render(request, 'Blog_Module/post_detail.html', {
        'post': post,
        'comments': comments,
        'related_posts': related_posts,
        'categories': categories,
        'tags': tags,
        'comment_form': comment_form,
    })


def add_comment(request, slug):
    post = get_object_or_404(Post, slug=slug, status='published')

    if request.method == 'POST':
        form = CommentForm(request.POST)
        body = request.POST.get('body', '').strip()

        if not body:
            messages.error(request, 'لطفاً متن نظر را وارد کنید.')
            return redirect('Blog_Module:post_detail', slug=slug)

        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()

        if request.user.is_authenticated:
            name = name or request.user.get_full_name() or request.user.username
            email = email or request.user.email
        else:
            if not name or not email:
                messages.error(request, 'لطفاً نام و ایمیل خود را وارد کنید.')
                return redirect('Blog_Module:post_detail', slug=slug)

        parent = None
        parent_id = request.POST.get('parent_id')
        if parent_id:
            parent = Comment.objects.filter(id=parent_id, post=post).first()

        Comment.objects.create(
            post=post,
            parent=parent,
            user=request.user if request.user.is_authenticated else None,
            name=name,
            email=email,
            body=body,
        )
        messages.success(request, 'نظر شما با موفقیت ثبت شد و پس از تایید نمایش داده خواهد شد.')

    return redirect('Blog_Module:post_detail', slug=slug)


def search_results(request):
    query = request.GET.get('q', '').strip()
    posts = Post.objects.none()

    if query:
        posts = Post.objects.filter(
            Q(title__icontains=query) | Q(content__icontains=query) | Q(excerpt__icontains=query),
            status='published'
        ).select_related('author', 'category')

    paginator = Paginator(posts, 6)
    page = request.GET.get('page')
    posts = paginator.get_page(page)

    categories = Category.objects.filter(is_active=True).annotate(
        post_count=Count('posts', filter=Q(posts__status='published'))
    )

    return render(request, 'Blog_Module/search_results.html', {
        'query': query,
        'posts': posts,
        'categories': categories,
    })
