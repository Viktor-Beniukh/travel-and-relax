from django import forms
from django.contrib.auth import get_user_model

User = get_user_model()


class UserEditRole(forms.ModelForm):

    class Meta:
        model = User
        fields = ("role",)
        widgets = {
            "role": forms.TextInput(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter User Role...",
                    "required": False
                }
            )
        }
