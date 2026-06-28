from django.contrib import admin
from .models import Category


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['title', 'parent', 'is_active', 'ordering', 'get_post_count', 'created_at']
    list_filter = ['is_active', 'parent']
    search_fields = ['title', 'description']
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ['is_active', 'ordering']
    list_per_page = 20

    def get_post_count(self, obj):
        return obj.get_post_count()
    get_post_count.short_description = 'تعداد مقالات'
