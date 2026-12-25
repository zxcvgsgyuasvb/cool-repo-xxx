from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Comment, Post, User


class RegistrationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        fields = ('username', 'email')


ProfileForm = forms.modelform_factory(
    User, fields=('first_name', 'last_name', 'username', 'email')
)


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = (
            'title', 'text', 'pub_date', 'is_published',
            'category', 'location', 'image',
        )
        widgets = {
            'pub_date': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={'type': 'datetime-local'},
            ),
        }


CommentForm = forms.modelform_factory(
    Comment,
    fields=('text',),
    widgets={'text': forms.Textarea(attrs={'rows': 3})},
)
