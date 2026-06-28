from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import (
    AuthenticationForm, PasswordResetForm, SetPasswordForm, PasswordChangeForm
)
from .models import UserProfile


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label='ایمیل یا نام کاربری',
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'email@example.com',
            'dir': 'ltr',
            'autocomplete': 'username',
        })
    )
    password = forms.CharField(
        label='رمز عبور',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'رمز عبور خود را وارد کنید',
            'autocomplete': 'current-password',
        })
    )
    remember_me = forms.BooleanField(
        label='مرا به خاطر بسپار',
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'custom-checkbox'})
    )


class RegisterForm(forms.ModelForm):
    full_name = forms.CharField(
        label='نام و نام خانوادگی',
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'نام کامل خود را وارد کنید',
        })
    )
    email = forms.EmailField(
        label='ایمیل',
        widget=forms.EmailInput(attrs={
            'class': 'form-input',
            'placeholder': 'email@example.com',
            'dir': 'ltr',
            'autocomplete': 'email',
        })
    )
    password = forms.CharField(
        label='رمز عبور',
        min_length=8,
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'حداقل ۸ کاراکتر',
            'autocomplete': 'new-password',
        })
    )
    password_confirm = forms.CharField(
        label='تکرار رمز عبور',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'رمز عبور را دوباره وارد کنید',
            'autocomplete': 'new-password',
        })
    )
    terms = forms.BooleanField(
        label='قوانین و مقررات را مطالعه کرده و می‌پذیرم',
        required=True,
        error_messages={'required': 'پذیرفتن قوانین الزامی است.'}
    )

    class Meta:
        model = User
        fields = ['email']

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('این ایمیل قبلاً ثبت شده است.')
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')
        if password and password_confirm and password != password_confirm:
            self.add_error('password_confirm', 'رمز عبور و تکرار آن مطابقت ندارند.')
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['email']
        full_name = self.cleaned_data['full_name'].strip()
        parts = full_name.rsplit(' ', 1)
        if len(parts) == 2:
            user.first_name = parts[0]
            user.last_name = parts[1]
        else:
            user.first_name = full_name
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class UserProfileForm(forms.ModelForm):
    first_name = forms.CharField(
        label='نام',
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-input'})
    )
    last_name = forms.CharField(
        label='نام خانوادگی',
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-input'})
    )
    email = forms.EmailField(
        label='ایمیل',
        widget=forms.EmailInput(attrs={'class': 'form-input', 'dir': 'ltr'})
    )

    class Meta:
        model = UserProfile
        fields = ['avatar', 'phone', 'bio']
        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-input', 'dir': 'ltr'}),
            'bio': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
            'avatar': forms.FileInput(attrs={'class': 'form-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['email'].initial = self.instance.user.email

    def save(self, commit=True):
        profile = super().save(commit=False)
        profile.user.first_name = self.cleaned_data['first_name']
        profile.user.last_name = self.cleaned_data['last_name']
        profile.user.email = self.cleaned_data['email']
        profile.user.save()
        if commit:
            profile.save()
        return profile


class CustomPasswordResetForm(PasswordResetForm):
    email = forms.EmailField(
        label='ایمیل',
        widget=forms.EmailInput(attrs={
            'class': 'form-input',
            'placeholder': 'email@example.com',
            'dir': 'ltr',
        })
    )


class CustomSetPasswordForm(SetPasswordForm):
    new_password1 = forms.CharField(
        label='رمز عبور جدید',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'حداقل ۸ کاراکتر',
        })
    )
    new_password2 = forms.CharField(
        label='تکرار رمز عبور جدید',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'رمز عبور را دوباره وارد کنید',
        })
    )


class CustomPasswordChangeForm(PasswordChangeForm):
    old_password = forms.CharField(
        label='رمز عبور فعلی',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'رمز عبور فعلی خود را وارد کنید',
        })
    )
    new_password1 = forms.CharField(
        label='رمز عبور جدید',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'حداقل ۸ کاراکتر',
        })
    )
    new_password2 = forms.CharField(
        label='تکرار رمز عبور جدید',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'رمز عبور را دوباره وارد کنید',
        })
    )
