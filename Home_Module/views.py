from django.shortcuts import render
from Blog_Module.models import Post
from Category_Module.models import Category


def home(request):
    posts = Post.objects.filter(
        status='published'
    ).select_related('author', 'category')[:6]

    categories = Category.objects.filter(is_active=True)

    return render(request, 'Home_Module/index.html', {
        'posts': posts,
        'categories': categories,
    })
