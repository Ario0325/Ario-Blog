from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from Core_Module.image_utils import compress_image


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile', verbose_name='کاربر')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name='آواتار')
    phone = models.CharField(max_length=15, blank=True, verbose_name='شماره تلفن')
    bio = models.TextField(max_length=500, blank=True, verbose_name='بیوگرافی')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ عضویت')

    class Meta:
        verbose_name = 'پروفایل کاربر'
        verbose_name_plural = 'پروفایل کاربران'

    def __str__(self):
        return f'پروفایل {self.user.get_full_name() or self.user.username}'

    def save(self, *args, **kwargs):
        if self.avatar:
            compress_image(self.avatar, max_width=400, max_height=400, quality=85)
        super().save(*args, **kwargs)

    @property
    def get_avatar_url(self):
        if self.avatar:
            return self.avatar.url
        return None


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()
