from django.core.cache import cache
from .models import SiteSettings, Newsletter


def site_settings(request):
    settings = cache.get('site_settings')
    if settings is None:
        settings = SiteSettings.load()
        cache.set('site_settings', settings, 300)
    newsletter_form = NewsletterForm()
    return {
        'site_settings': settings,
        'newsletter_form': newsletter_form,
    }


class NewsletterForm:
    def __init__(self):
        self.fields = {'email': True}
