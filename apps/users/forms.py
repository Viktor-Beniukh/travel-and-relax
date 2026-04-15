from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm

from phonenumber_field.formfields import PhoneNumberField


from apps.users.models import User, Profile


class UserRegisterForm(UserCreationForm):

    class Meta:
        model = User
        fields = (
            "email",
            "username",
            "password1",
            "password2",
        )


class UserLoginForm(AuthenticationForm):
    username = forms.EmailField()

    class Meta:
        model = User
        fields = ("username", "password")


class UserUpdateForm(forms.ModelForm):
    phone_number = PhoneNumberField(
        required=False,
        widget=forms.TextInput(
            attrs={
                "placeholder": "+380...",
                "class": "form-control rounded-3",
                "type": "tel"
            }
        )
    )

    class Meta:
        model = User
        fields = ["first_name", "last_name", "phone_number"]

        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-control rounded-3"}),
            "last_name": forms.TextInput(attrs={"class": "form-control rounded-3"}),
        }


class ProfileUpdateForm(forms.ModelForm):
    image = forms.ImageField(
        required=False,
        widget=forms.ClearableFileInput(
            attrs={
                "class": "form-control rounded-3",
                "style": "cursor: pointer"
            }
        )
    )

    class Meta:
        model = Profile
        fields = [
            "image",
            "bio",
            "facebook",
            "twitter",
            "instagram",
            "telegram",
            "linkedin",
            "github",
            "youtube",
        ]

        widgets = {
            "bio": forms.Textarea(attrs={"class": "form-control rounded-3", "rows": 3}),
            "facebook": forms.TextInput(attrs={"class": "form-control rounded-3"}),
            "twitter": forms.TextInput(attrs={"class": "form-control rounded-3"}),
            "instagram": forms.TextInput(attrs={"class": "form-control rounded-3"}),
            "telegram": forms.TextInput(attrs={"class": "form-control rounded-3"}),
            "linkedin": forms.TextInput(attrs={"class": "form-control rounded-3"}),
            "github": forms.TextInput(attrs={"class": "form-control rounded-3"}),
            "youtube": forms.TextInput(attrs={"class": "form-control rounded-3"}),
        }
