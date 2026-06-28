from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from Core_Module.image_utils import compress_image


class Category(models.Model):
    title = models.CharField(max_length=200, verbose_name='عنوان')
    slug = models.SlugField(max_length=200, unique=True, allow_unicode=True, verbose_name='اسلاگ')
    description = models.TextField(blank=True, verbose_name='توضیحات')
    icon = models.CharField(max_length=50, default='bx-folder', verbose_name='آیکون (Boxicons)')
    image = models.ImageField(upload_to='categories/', blank=True, null=True, verbose_name='تصویر')
    parent = models.ForeignKey(
        'self', on_delete=models.CASCADE, null=True, blank=True,
        related_name='children', verbose_name='دسته‌بندی والد'
    )
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    ordering = models.PositiveIntegerField(default=0, verbose_name='ترتیب نمایش')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')

    class Meta:
        verbose_name = 'دسته‌بندی'
        verbose_name_plural = 'دسته‌بندی‌ها'
        ordering = ['ordering', 'title']
        indexes = [
            models.Index(fields=['is_active', 'ordering']),
            models.Index(fields=['is_active', 'parent']),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title, allow_unicode=True)
        if self.image:
            compress_image(self.image, max_width=800, max_height=600, quality=85)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('Category_Module:category_detail', args=[self.slug])

    def get_post_count(self):
        return self.posts.filter(status='published').count()
