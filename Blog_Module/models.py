from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.contrib.auth.models import User
from Core_Module.image_utils import compress_image


class Tag(models.Model):
    title = models.CharField(max_length=100, verbose_name='عنوان')
    slug = models.SlugField(max_length=100, unique=True, allow_unicode=True, verbose_name='اسلاگ')

    class Meta:
        verbose_name = 'برچسب'
        verbose_name_plural = 'برچسب‌ها'
        ordering = ['title']
        db_table = 'category_module_tag'

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title, allow_unicode=True)
        super().save(*args, **kwargs)


class Post(models.Model):
    STATUS_CHOICES = [
        ('draft', 'پیش‌نویس'),
        ('published', 'منتشر شده'),
    ]

    title = models.CharField(max_length=300, verbose_name='عنوان')
    slug = models.SlugField(max_length=300, unique=True, allow_unicode=True, verbose_name='اسلاگ')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blog_posts', verbose_name='نویسنده')
    category = models.ForeignKey('Category_Module.Category', on_delete=models.SET_NULL, null=True, related_name='posts', verbose_name='دسته‌بندی')
    tags = models.ManyToManyField(Tag, blank=True, related_name='posts', verbose_name='برچسب‌ها')
    excerpt = models.TextField(max_length=500, blank=True, verbose_name='خلاصه')
    content = models.TextField(verbose_name='محتوا')
    cover_image = models.ImageField(upload_to='posts/covers/', blank=True, null=True, verbose_name='تصویر کاور')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='draft', verbose_name='وضعیت')
    read_time = models.PositiveIntegerField(default=5, verbose_name='زمان مطالعه (دقیقه)')
    views_count = models.PositiveIntegerField(default=0, verbose_name='بازدید')
    is_featured = models.BooleanField(default=False, verbose_name='ویژه')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = 'مقاله'
        verbose_name_plural = 'مقالات'
        ordering = ['-created_at']
        db_table = 'category_module_post'
        indexes = [
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['status', 'category']),
            models.Index(fields=['status', 'views_count']),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title, allow_unicode=True)
        if self.cover_image:
            compress_image(self.cover_image, max_width=1200, max_height=800, quality=85)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('Blog_Module:post_detail', args=[self.slug])


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments', verbose_name='مقاله')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies', verbose_name='والد')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='blog_comments', verbose_name='کاربر')
    name = models.CharField(max_length=100, verbose_name='نام')
    email = models.EmailField(verbose_name='ایمیل')
    body = models.TextField(max_length=5000, verbose_name='متن نظر')
    is_approved = models.BooleanField(default=False, verbose_name='تایید شده')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ')

    class Meta:
        verbose_name = 'نظر'
        verbose_name_plural = 'نظرات'
        ordering = ['-created_at']
        db_table = 'category_module_comment'
        indexes = [
            models.Index(fields=['is_approved', 'post']),
            models.Index(fields=['post', 'parent', 'is_approved']),
        ]

    def __str__(self):
        return f'{self.name} - {self.post.title[:30]}'
