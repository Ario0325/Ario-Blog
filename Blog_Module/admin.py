from django.contrib import admin
from django.db import models
from ckeditor.widgets import CKEditorWidget
from .models import Tag, Post, Comment


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['title', 'slug']
    search_fields = ['title']
    prepopulated_fields = {'slug': ('title',)}


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'category', 'status', 'is_featured', 'read_time', 'views_count', 'created_at']
    list_filter = ['status', 'category', 'is_featured']
    search_fields = ['title', 'content']
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ['status', 'is_featured']
    raw_id_fields = ['author']
    list_per_page = 20
    date_hierarchy = 'created_at'
    formfield_overrides = {
        models.TextField: {'widget': CKEditorWidget()},
    }


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['name', 'post', 'is_approved', 'created_at']
    list_filter = ['is_approved', 'created_at']
    search_fields = ['name', 'email', 'body']
    list_editable = ['is_approved']
    list_per_page = 20
    actions = ['approve_comments']

    def approve_comments(self, request, queryset):
        queryset.update(is_approved=True)
    approve_comments.short_description = 'تایید نظرات انتخاب شده'
