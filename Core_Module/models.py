from django.db import models
from .image_utils import compress_image


class SiteSettings(models.Model):
    site_name = models.CharField(max_length=100, default='آریو بلاگ', verbose_name='نام سایت')
    site_description = models.TextField(blank=True, default='مجله آنلاین فارسی', verbose_name='توضیحات سایت')
    logo_text = models.CharField(max_length=50, default='آریو بلاگ', verbose_name='متن لوگو')
    hero_image = models.ImageField(upload_to='settings/', blank=True, null=True, verbose_name='تصویر هیرو')

    about_title = models.CharField(max_length=200, default='داستان ما', verbose_name='عنوان درباره ما')
    about_text = models.TextField(blank=True, verbose_name='متن درباره ما')
    mission_title = models.CharField(max_length=200, default='ماموریت ما', verbose_name='عنوان ماموریت')
    mission_text = models.TextField(blank=True, verbose_name='متن ماموریت')

    stat_posts = models.CharField(max_length=20, default='۵۰۰+', verbose_name='آمار مقالات')
    stat_readers = models.CharField(max_length=20, default='۵۰K+', verbose_name='آمار خوانندگان')
    stat_years = models.CharField(max_length=20, default='۶', verbose_name='آمار سال فعالیت')
    stat_authors = models.CharField(max_length=20, default='۱۲', verbose_name='آمار نویسندگان')

    email = models.EmailField(default='info@arioblog.ir', verbose_name='ایمیل')
    phone = models.CharField(max_length=20, default='۰۲۱-۱۲۳۴۵۶۷۸', verbose_name='تلفن')
    address = models.CharField(max_length=300, default='تهران، خیابان ولیعصر', verbose_name='آدرس')
    working_hours = models.CharField(max_length=100, default='شنبه تا چهارشنبه: ۹ صبح تا ۶ عصر', verbose_name='ساعات کاری')

    social_twitter = models.URLField(blank=True, verbose_name='توییتر')
    social_instagram = models.URLField(blank=True, verbose_name='اینستاگرام')
    social_telegram = models.URLField(blank=True, verbose_name='تلگرام')
    social_linkedin = models.URLField(blank=True, verbose_name='لینکدین')
    social_github = models.URLField(blank=True, verbose_name='گیت‌هاب')

    footer_text = models.TextField(blank=True, default='مجله آنلاین فارسی با هدف ارتقای دانش و آگاهی جامعه فارسی‌زبان در حوزه تکنولوژی، برنامه‌نویسی و طراحی.', verbose_name='متن فوتر')
    copyright_text = models.CharField(max_length=200, default='© ۱۴۰۳ آریو بلاگ. تمامی حقوق محفوظ است.', verbose_name='متن کپی‌رایت')

    class Meta:
        verbose_name = 'تنظیمات سایت'
        verbose_name_plural = 'تنظیمات سایت'

    def __str__(self):
        return self.site_name

    def save(self, *args, **kwargs):
        self.pk = 1
        if self.hero_image:
            compress_image(self.hero_image, max_width=1600, max_height=900, quality=85)
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class TeamMember(models.Model):
    name = models.CharField(max_length=100, verbose_name='نام')
    role = models.CharField(max_length=100, verbose_name='سمت')
    bio = models.TextField(blank=True, verbose_name='بیوگرافی')
    avatar = models.ImageField(upload_to='team/', blank=True, null=True, verbose_name='عکس')
    ordering = models.PositiveIntegerField(default=0, verbose_name='ترتیب')

    class Meta:
        verbose_name = 'عضو تیم'
        verbose_name_plural = 'اعضای تیم'
        ordering = ['ordering']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if self.avatar:
            compress_image(self.avatar, max_width=400, max_height=400, quality=85)
        super().save(*args, **kwargs)


class Newsletter(models.Model):
    email = models.EmailField(unique=True, verbose_name='ایمیل')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ عضویت')

    class Meta:
        verbose_name = 'عضو خبرنامه'
        verbose_name_plural = 'اعضای خبرنامه'
        ordering = ['-created_at']

    def __str__(self):
        return self.email


class ContactMessage(models.Model):
    name = models.CharField(max_length=100, verbose_name='نام')
    email = models.EmailField(verbose_name='ایمیل')
    subject = models.CharField(max_length=200, verbose_name='موضوع')
    message = models.TextField(verbose_name='پیام')
    is_read = models.BooleanField(default=False, verbose_name='خوانده شده')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ')

    class Meta:
        verbose_name = 'پیام تماس'
        verbose_name_plural = 'پیام‌های تماس'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} - {self.subject}'
