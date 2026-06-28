from django.urls import path
from . import views

app_name = 'Category_Module'

urlpatterns = [
    path('categories/', views.category_list, name='category_list'),
    path('category/<slug:slug>/', views.category_detail, name='category_detail'),
]
