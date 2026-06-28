from django import forms
from Blog_Module.models import Post, Comment
from Category_Module.models import Category
from Core_Module.models import SiteSettings
from ckeditor.widgets import CKEditorWidget


class AdminPostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'category', 'excerpt', 'content', 'cover_image', 'status', 'read_time', 'is_featured']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'عنوان مقاله'}),
            'category': forms.Select(attrs={'class': 'form-input'}),
            'excerpt': forms.Textarea(attrs={'class': 'form-input', 'rows': 3, 'placeholder': 'خلاصه مقاله...'}),
            'content': CKEditorWidget(config_name='default'),
            'cover_image': forms.FileInput(attrs={'class': 'form-input'}),
            'status': forms.Select(attrs={'class': 'form-input'}),
            'read_time': forms.NumberInput(attrs={'class': 'form-input', 'min': 1}),
            'is_featured': forms.CheckboxInput(attrs={'class': 'custom-checkbox'}),
        }


class AdminCategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['title', 'description', 'icon', 'image', 'parent', 'is_active', 'ordering']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'عنوان دسته‌بندی'}),
            'description': forms.Textarea(attrs={'class': 'form-input', 'rows': 3, 'placeholder': 'توضیحات...'}),
            'icon': forms.TextInput(attrs={'class': 'form-input', 'dir': 'ltr', 'placeholder': 'bx-folder'}),
            'image': forms.FileInput(attrs={'class': 'form-input'}),
            'parent': forms.Select(attrs={'class': 'form-input'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'custom-checkbox'}),
            'ordering': forms.NumberInput(attrs={'class': 'form-input', 'min': 0}),
        }


class AdminSettingsForm(forms.ModelForm):
    class Meta:
        model = SiteSettings
        fields = [
            'site_name', 'site_description', 'logo_text', 'hero_image',
            'about_title', 'about_text', 'mission_title', 'mission_text',
            'stat_posts', 'stat_readers', 'stat_years', 'stat_authors',
            'email', 'phone', 'address', 'working_hours',
            'social_twitter', 'social_instagram', 'social_telegram', 'social_linkedin', 'social_github',
            'footer_text', 'copyright_text',
        ]
        widgets = {
            'site_name': forms.TextInput(attrs={'class': 'form-input'}),
            'site_description': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
            'logo_text': forms.TextInput(attrs={'class': 'form-input'}),
            'hero_image': forms.FileInput(attrs={'class': 'form-input'}),
            'about_title': forms.TextInput(attrs={'class': 'form-input'}),
            'about_text': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
            'mission_title': forms.TextInput(attrs={'class': 'form-input'}),
            'mission_text': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
            'stat_posts': forms.TextInput(attrs={'class': 'form-input'}),
            'stat_readers': forms.TextInput(attrs={'class': 'form-input'}),
            'stat_years': forms.TextInput(attrs={'class': 'form-input'}),
            'stat_authors': forms.TextInput(attrs={'class': 'form-input'}),
            'email': forms.EmailInput(attrs={'class': 'form-input', 'dir': 'ltr'}),
            'phone': forms.TextInput(attrs={'class': 'form-input', 'dir': 'ltr'}),
            'address': forms.TextInput(attrs={'class': 'form-input'}),
            'working_hours': forms.TextInput(attrs={'class': 'form-input'}),
            'social_twitter': forms.URLInput(attrs={'class': 'form-input', 'dir': 'ltr', 'placeholder': 'https://'}),
            'social_instagram': forms.URLInput(attrs={'class': 'form-input', 'dir': 'ltr', 'placeholder': 'https://'}),
            'social_telegram': forms.URLInput(attrs={'class': 'form-input', 'dir': 'ltr', 'placeholder': 'https://'}),
            'social_linkedin': forms.URLInput(attrs={'class': 'form-input', 'dir': 'ltr', 'placeholder': 'https://'}),
            'social_github': forms.URLInput(attrs={'class': 'form-input', 'dir': 'ltr', 'placeholder': 'https://'}),
            'footer_text': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
            'copyright_text': forms.TextInput(attrs={'class': 'form-input'}),
        }
