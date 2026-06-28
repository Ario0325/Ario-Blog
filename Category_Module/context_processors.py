from django.core.cache import cache
from .models import Category


def navbar_categories(request):
    categories = cache.get('navbar_categories')
    if categories is None:
        categories = list(Category.objects.filter(is_active=True, parent=None)[:6])
        cache.set('navbar_categories', categories, 300)
    return {'navbar_categories': categories}
