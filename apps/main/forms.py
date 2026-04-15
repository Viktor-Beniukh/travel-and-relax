from django import forms

from apps.main.models import Review


class ContactForm(forms.Form):
    name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(
            attrs={
                "class": "form-control border-0",
                "placeholder": "Enter Your Name..."
            }
        ),
        label="Name",
        required=True
    )
    email = forms.EmailField(
        widget=forms.EmailInput(
            attrs={
                "class": "form-control border-0",
                "placeholder": "Enter Your Email..."
            }
        ),
        label="Email",
        required=True
    )
    subject = forms.CharField(
        max_length=100,
        widget=forms.TextInput(
            attrs={
                "class": "form-control border-0",
                "placeholder": "Enter Subject..."
            }
        ),
        label="Subject",
        required=True
    )
    message = forms.CharField(
        widget=forms.Textarea(
            attrs={
                "class": "form-control border-0",
                "style": "height: 160px",
                "placeholder": "Leave a message here...",
                "rows": 5,
            }
        ),
        label="Message",
        required=True
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            if self[field].errors:
                self.fields[field].widget.attrs.update(
                    {"class": "form-control is-invalid"}
                )


class ReviewForm(forms.ModelForm):
    content = forms.CharField(
        widget=forms.Textarea(attrs={
            "class": "form-control rounded-3",
            "rows": 5,
            "required": True
        })
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            if self[field].errors:
                self.fields[field].widget.attrs.update(
                    {"class": "form-control is-invalid"}
                )

    class Meta:
        model = Review
        fields = ("content",)
