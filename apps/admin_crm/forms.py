from decimal import Decimal

from django import forms
from django.contrib.auth import get_user_model

from apps.booking.models import Booking
from apps.destinations.models import (
    Country,
    Amenity,
    Destination,
    Hotel,
    HotelImage,
    Room,
    RoomImage
)
from apps.pricing.models import RoomDiscount, SeasonalPrice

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


class RoomDiscountValidator:
    @staticmethod
    def validate(*, discount_type, value, date_from, date_to):
        errors = {}

        if value is not None and value < 0:
            errors["value"] = "Value cannot be negative"

        is_percent = discount_type == RoomDiscount.DiscountType.PERCENT

        if is_percent and value is not None and value > 100:
            errors["value"] = "Percent cannot exceed 100%"

        if date_from and not date_to:
            errors["date_to"] = "Date to is required if date from is set"

        if date_to and not date_from:
            errors["date_from"] = "Date from is required if date to is set"

        if date_from and date_to and date_to < date_from:
            errors["date_to"] = "Date to must be after date from."

        return errors


class BaseRoomDiscountForm(forms.ModelForm):
    def clean(self):
        cleaned_data = super().clean()

        errors = RoomDiscountValidator.validate(
            discount_type=cleaned_data.get("discount_type"),
            value=cleaned_data.get("value"),
            date_from=cleaned_data.get("date_from"),
            date_to=cleaned_data.get("date_to"),
        )

        for field, error in errors.items():
            self.add_error(field, error)

        return cleaned_data


class RoomDiscountCreateForm(BaseRoomDiscountForm):
    class Meta:
        model = RoomDiscount
        fields = (
            "name",
            "discount_type",
            "value",
            "room",
            "date_from",
            "date_to",
        )

        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter Discount Name...",
                }
            ),
            "discount_type": forms.Select(
                attrs={
                    "class": "form-select rounded-3",
                }
            ),
            "value": forms.NumberInput(
                attrs={
                    "class": "form-control rounded-3",
                    "min": 0,
                    "step": "0.01"
                }
            ),
            "room": forms.Select(
                attrs={
                    "class": "form-select rounded-3",
                }
            ),
            "date_from": forms.DateInput(
                attrs={
                    "class": "form-control rounded-3",
                    "type": "date",
                }
            ),
            "date_to": forms.DateInput(
                attrs={
                    "class": "form-control rounded-3",
                    "type": "date",
                }
            ),
        }


class RoomDiscountEditForm(BaseRoomDiscountForm):
    class Meta:
        model = RoomDiscount
        fields = (
            "name",
            "discount_type",
            "value",
            "date_from",
            "date_to",
        )

        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter Discount Name...",
                }
            ),
            "discount_type": forms.Select(
                attrs={
                    "class": "form-select rounded-3",
                }
            ),
            "value": forms.NumberInput(
                attrs={
                    "class": "form-control rounded-3",
                    "min": 0,
                    "step": "0.01"
                }
            ),
            "date_from": forms.DateInput(
                attrs={
                    "class": "form-control rounded-3",
                    "type": "date",
                }
            ),
            "date_to": forms.DateInput(
                attrs={
                    "class": "form-control rounded-3",
                    "type": "date",
                }
            ),
        }


class SeasonalPriceCreateForm(forms.ModelForm):
    price_multiplier = forms.DecimalField(
        min_value=Decimal("0.1"),
        max_value=Decimal("5.0"),
        step_size=Decimal("0.01"),
        help_text="Range: 0.1 (discount) → 5.0 (peak season)",
        widget=forms.NumberInput(
            attrs={
                "class": "form-control rounded-3",
            }
        )
    )

    class Meta:
        model = SeasonalPrice
        fields = (
            "name",
            "price_multiplier",
            "room",
            "date_from",
            "date_to",
        )

        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter Seasonal Name...",
                }
            ),
            "room": forms.Select(
                attrs={
                    "class": "form-select rounded-3",
                }
            ),
            "date_from": forms.DateInput(
                attrs={
                    "class": "form-control rounded-3",
                    "type": "date",
                }
            ),
            "date_to": forms.DateInput(
                attrs={
                    "class": "form-control rounded-3",
                    "type": "date",
                }
            ),
        }


class SeasonalPriceEditForm(forms.ModelForm):
    class Meta:
        model = SeasonalPrice
        fields = (
            "name",
            "date_from",
            "date_to",
        )

        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter Seasonal Name...",
                }
            ),
            "date_from": forms.DateInput(
                attrs={
                    "class": "form-control rounded-3",
                    "type": "date",
                }
            ),
            "date_to": forms.DateInput(
                attrs={
                    "class": "form-control rounded-3",
                    "type": "date",
                }
            ),
        }


class BookingNotesForm(forms.ModelForm):
    class Meta:
        model = Booking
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
