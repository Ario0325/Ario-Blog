import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('Category_Module', '0002_remove_post_tag_comment'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        # Add models to Django state only — tables already exist in the database.
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.CreateModel(
                    name='Tag',
                    fields=[
                        ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                        ('title', models.CharField(max_length=100, verbose_name='عنوان')),
                        ('slug', models.SlugField(allow_unicode=True, max_length=100, unique=True, verbose_name='اسلاگ')),
                    ],
                    options={
                        'verbose_name': 'برچسب',
                        'verbose_name_plural': 'برچسب‌ها',
                        'ordering': ['title'],
                        'db_table': 'category_module_tag',
                    },
                ),
                migrations.CreateModel(
                    name='Post',
                    fields=[
                        ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                        ('title', models.CharField(max_length=300, verbose_name='عنوان')),
                        ('slug', models.SlugField(allow_unicode=True, max_length=300, unique=True, verbose_name='اسلاگ')),
                        ('excerpt', models.TextField(blank=True, max_length=500, verbose_name='خلاصه')),
                        ('content', models.TextField(verbose_name='محتوا')),
                        ('cover_image', models.ImageField(blank=True, null=True, upload_to='posts/covers/', verbose_name='تصویر کاور')),
                        ('status', models.CharField(choices=[('draft', 'پیش‌نویس'), ('published', 'منتشر شده')], default='draft', max_length=10, verbose_name='وضعیت')),
                        ('read_time', models.PositiveIntegerField(default=5, verbose_name='زمان مطالعه (دقیقه)')),
                        ('views_count', models.PositiveIntegerField(default=0, verbose_name='بازدید')),
                        ('is_featured', models.BooleanField(default=False, verbose_name='ویژه')),
                        ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')),
                        ('updated_at', models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')),
                        ('author', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='blog_posts', to=settings.AUTH_USER_MODEL, verbose_name='نویسنده')),
                        ('category', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='posts', to='Category_Module.category', verbose_name='دسته‌بندی')),
                        ('tags', models.ManyToManyField(blank=True, related_name='posts', to='Blog_Module.tag', verbose_name='برچسب‌ها')),
                    ],
                    options={
                        'verbose_name': 'مقاله',
                        'verbose_name_plural': 'مقالات',
                        'ordering': ['-created_at'],
                        'db_table': 'category_module_post',
                    },
                ),
                migrations.CreateModel(
                    name='Comment',
                    fields=[
                        ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                        ('name', models.CharField(max_length=100, verbose_name='نام')),
                        ('email', models.EmailField(max_length=254, verbose_name='ایمیل')),
                        ('body', models.TextField(verbose_name='متن نظر')),
                        ('is_approved', models.BooleanField(default=False, verbose_name='تایید شده')),
                        ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='تاریخ')),
                        ('parent', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='replies', to='Blog_Module.comment', verbose_name='والد')),
                        ('post', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='comments', to='Blog_Module.post', verbose_name='مقاله')),
                        ('user', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='blog_comments', to=settings.AUTH_USER_MODEL, verbose_name='کاربر')),
                    ],
                    options={
                        'verbose_name': 'نظر',
                        'verbose_name_plural': 'نظرات',
                        'ordering': ['-created_at'],
                        'db_table': 'category_module_comment',
                    },
                ),
            ],
            database_operations=[],
        ),
    ]
