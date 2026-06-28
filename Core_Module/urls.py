from django.urls import path
from . import views

app_name = 'Core_Module'

urlpatterns = [
    path('newsletter/subscribe/', views.newsletter_subscribe, name='newsletter_subscribe'),
    path('contact/submit/', views.contact_submit, name='contact_submit'),
    path('contact/', views.contact_page, name='contact'),
    path('about/', views.about_page, name='about'),
]
