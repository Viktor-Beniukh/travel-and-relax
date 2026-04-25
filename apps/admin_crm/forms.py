from django import forms
from django.contrib.auth import get_user_model

from apps.destinations.models import Country, Amenity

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


class CountryForm(forms.ModelForm):
    class Meta:
        model = Country
        fields = ["name", "code"]

        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter Country...",
                    "required": True
                }
            ),
            "code": forms.TextInput(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter Country Code...",
                    "required": True
                }
            ),
        }


class AmenityForm(forms.ModelForm):
    class Meta:
        model = Amenity
        fields = ["name", "icon"]

        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter Amenity Name...",
                    "required": True
                }
            ),
            "icon": forms.TextInput(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter Amenity Icon...",
                    "required": True
                }
            ),
        }
