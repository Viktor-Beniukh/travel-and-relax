from django import forms

from apps.blog.models import Post, Comment


class PostForm(forms.ModelForm):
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
        model = Post
        fields = ["title", "content", "excerpt", "image"]

        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter Title...",
                    "required": True
                }
            ),
            "content": forms.Textarea(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter  Content...",
                    "rows": 4,
                    "required": True
                }
            ),
            "excerpt": forms.Textarea(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter  Text...",
                    "rows": 3,
                    "required": False
                },
            ),
        }


class CommentForm(forms.ModelForm):

    class Meta:
        model = Comment
        fields = ["content"]

        widgets = {
            "content": forms.Textarea(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Enter  Content...",
                    "rows": 4,
                    "required": True
                }
            )
        }
