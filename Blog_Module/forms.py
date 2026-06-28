from django import forms
from .models import Comment


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['name', 'email', 'body']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'نام شما',
                'maxlength': '100',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-input',
                'placeholder': 'ایمیل شما',
                'maxlength': '254',
                'dir': 'ltr',
            }),
            'body': forms.Textarea(attrs={
                'class': 'form-input',
                'placeholder': 'نظر خود را بنویسید...',
                'rows': 4,
                'maxlength': '5000',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['name'].required = False
        self.fields['email'].required = False
