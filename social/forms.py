from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from .models import Comment, Post, Profile


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=60, required=True)
    last_name = forms.CharField(max_length=60, required=False)

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"


class StyledLoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ("content", "image")
        widgets = {
            "content": forms.Textarea(
                attrs={
                    "class": "form-control composer-input",
                    "rows": 3,
                    "placeholder": "Share an update, idea, or project milestone...",
                }
            ),
            "image": forms.ClearableFileInput(attrs={"class": "form-control", "accept": "image/*"}),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ("content",)
        widgets = {
            "content": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Write a comment..."}
            )
        }


class ProfileEditForm(forms.ModelForm):
    first_name = forms.CharField(max_length=60, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
    last_name = forms.CharField(max_length=60, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))

    class Meta:
        model = Profile
        fields = ("bio", "location", "website", "accent_color", "avatar")
        widgets = {
            "bio": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Tell people about yourself..."}),
            "location": forms.TextInput(attrs={"class": "form-control", "placeholder": "San Francisco, CA"}),
            "website": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://yoursite.com"}),
            "accent_color": forms.TextInput(attrs={"class": "form-control", "type": "color"}),
            "avatar": forms.ClearableFileInput(attrs={"class": "form-control", "accept": "image/*"}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields["first_name"].initial = user.first_name
            self.fields["last_name"].initial = user.last_name
