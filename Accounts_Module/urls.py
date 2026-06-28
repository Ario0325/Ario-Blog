from django.urls import path
from . import views

app_name = 'Accounts_Module'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/edit/', views.edit_profile, name='edit_profile'),
    path('dashboard/change-password/', views.change_password, name='change_password'),
    path('password-reset/', views.CustomPasswordResetView.as_view(), name='password_reset'),
    path('password-reset/done/', views.CustomPasswordResetDoneView.as_view(), name='password_reset_done'),
    path('password-reset/<uidb64>/<token>/', views.CustomPasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('password-reset/complete/', views.CustomPasswordResetCompleteView.as_view(), name='password_reset_complete'),

    # Admin Panel
    path('admin/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/posts/', views.admin_posts, name='admin_posts'),
    path('admin/posts/create/', views.admin_post_create, name='admin_post_create'),
    path('admin/posts/<int:pk>/edit/', views.admin_post_edit, name='admin_post_edit'),
    path('admin/posts/<int:pk>/delete/', views.admin_post_delete, name='admin_post_delete'),
    path('admin/comments/', views.admin_comments, name='admin_comments'),
    path('admin/comments/<int:pk>/approve/', views.admin_comment_approve, name='admin_comment_approve'),
    path('admin/comments/<int:pk>/delete/', views.admin_comment_delete, name='admin_comment_delete'),
    path('admin/categories/', views.admin_categories, name='admin_categories'),
    path('admin/categories/create/', views.admin_category_create, name='admin_category_create'),
    path('admin/categories/<int:pk>/edit/', views.admin_category_edit, name='admin_category_edit'),
    path('admin/categories/<int:pk>/delete/', views.admin_category_delete, name='admin_category_delete'),
    path('admin/users/', views.admin_users, name='admin_users'),
    path('admin/messages/', views.admin_messages, name='admin_messages'),
    path('admin/messages/<int:pk>/', views.admin_message_detail, name='admin_message_detail'),
    path('admin/messages/<int:pk>/delete/', views.admin_message_delete, name='admin_message_delete'),
    path('admin/media/', views.admin_media, name='admin_media'),
    path('admin/settings/', views.admin_settings, name='admin_settings'),
]
