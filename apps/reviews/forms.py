from django import forms

from apps.reviews.models import HotelReview


class HotelReviewForm(forms.ModelForm):
    class Meta:
        model = HotelReview
        fields = ["rating", "comment"]

        widgets = {
            "rating": forms.NumberInput(
                attrs={
                    "class": "form-control rounded-3",
                    "min": 1,
                    "max": 5,
                    "placeholder": "Enter Hotel Rating...",
                }
            ),
            "comment": forms.Textarea(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter  Your Comment...",
                    "rows": 4
                }
            ),
        }
