from django import forms
from django.contrib.auth import get_user_model

from apps.destinations.models import (
    Country,
    Amenity,
    Destination,
    Hotel,
    HotelImage,
    Room,
    RoomImage
)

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


class DestinationForm(forms.ModelForm):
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
        model = Destination
        fields = [
            "name",
            "country",
            "description",
            "image",
        ]
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter Destination Name...",
                    "required": True
                }
            ),
            "country": forms.Select(
                attrs={
                    "class": "form-select rounded-3",
                    "required": True,
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter description...",
                    "rows": 4
                }
            ),
        }


class DestinationEditForm(forms.ModelForm):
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
        model = Destination
        fields = [
            "name",
            "description",
            "image",
        ]
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter Destination Name...",
                    "required": True
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter description...",
                    "rows": 4
                }
            ),
        }


class HotelCreateForm(forms.ModelForm):
    amenities = forms.ModelMultipleChoiceField(
        queryset=Amenity.objects.all(),
        widget=forms.CheckboxSelectMultiple(),
        initial=False,
        required=False,
    )

    class Meta:
        model = Hotel
        fields = [
            "name",
            "address",
            "destination",
            "description",
            "amenities"
        ]

        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter Hotel Name...",
                    "required": True
                }
            ),
            "address": forms.TextInput(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter Hotel Address...",
                    "required": True
                }
            ),
            "destination": forms.Select(
                attrs={
                    "class": "form-select rounded-3",
                    "required": True,
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter description...",
                    "rows": 4
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["amenities"].label_from_instance = lambda obj: obj.name


class HotelEditForm(forms.ModelForm):
    amenities = forms.ModelMultipleChoiceField(
        queryset=Amenity.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False,
    )

    class Meta:
        model = Hotel
        fields = [
            "name",
            "address",
            "stars",
            "description",
            "amenities"
        ]

        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter Hotel Name...",
                    "required": True
                }
            ),
            "address": forms.TextInput(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter Hotel Address...",
                    "required": True
                }
            ),
            "stars": forms.NumberInput(
                attrs={
                    "class": "form-control rounded-3",
                    "min": 1,
                    "max": 5,
                    "placeholder": "Enter Hotel Star...",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter description...",
                    "rows": 4
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["amenities"].label_from_instance = lambda obj: obj.name


class HotelImageForm(forms.ModelForm):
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
        model = HotelImage
        fields = ["image", "is_main", "order"]

        widgets = {
            "order": forms.NumberInput(
                attrs={
                    "class": "rounded-2 p-1",
                    "min": 0,
                }
            )
        }


class RoomCreateForm(forms.ModelForm):
    price_per_night = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            "class": "form-control",
            "placeholder": "Enter room price...",
            "min": 0,
            "step": 0.01,
            "required": True,
        })
    )

    amenities = forms.ModelMultipleChoiceField(
        queryset=Amenity.objects.all(),
        widget=forms.CheckboxSelectMultiple(),
        initial=False,
        required=False,
    )

    class Meta:
        model = Room
        fields = [
            "name",
            "capacity",
            "price_per_night",
            "hotel",
            "description",
            "amenities"
        ]

        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter Room Name...",
                    "required": True
                }
            ),
            "capacity": forms.NumberInput(
                attrs={
                    "class": "form-control rounded-3",
                    "min": 1,
                    "placeholder": "Enter Room capacity...",
                }
            ),
            "hotel": forms.Select(
                attrs={
                    "class": "form-select rounded-3",
                    "required": True,
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter description...",
                    "rows": 4
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["amenities"].label_from_instance = lambda obj: obj.name


class RoomEditForm(forms.ModelForm):
    amenities = forms.ModelMultipleChoiceField(
        queryset=Amenity.objects.all(),
        widget=forms.CheckboxSelectMultiple(),
        initial=False,
        required=False,
    )

    class Meta:
        model = Room
        fields = [
            "name",
            "capacity",
            "description",
            "amenities"
        ]

        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter Room Name...",
                    "required": True
                }
            ),
            "capacity": forms.NumberInput(
                attrs={
                    "class": "form-control rounded-3",
                    "min": 1,
                    "placeholder": "Enter Room capacity...",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter description...",
                    "rows": 4
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["amenities"].label_from_instance = lambda obj: obj.name


class RoomImageForm(forms.ModelForm):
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
        model = RoomImage
        fields = ["image", "is_main", "order"]

        widgets = {
            "order": forms.NumberInput(
                attrs={
                    "class": "rounded-2 p-1",
                    "min": 0,
                }
            )
        }


class RoomNotesForm(forms.ModelForm):
    class Meta:
        model = Room
        fields = ["notes"]

        widgets = {
            "notes": forms.Textarea(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter note...",
                    "rows": 4,
                    "required": True
                },
            ),

        }
