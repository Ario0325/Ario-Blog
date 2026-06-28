from django.urls import path
from . import views

app_name = 'Blog_Module'

urlpatterns = [
    path('blog/', views.blog_list, name='blog_list'),
    path('post/<slug:slug>/', views.post_detail, name='post_detail'),
    path('post/<slug:slug>/comment/', views.add_comment, name='add_comment'),
    path('search/', views.search_results, name='search'),
]
