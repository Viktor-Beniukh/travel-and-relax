import json
import pytest
from django import forms

from django.test import RequestFactory

from apps.blog.services.render_comment_form_helper import (
    render_comment_form_response
)


class CommentTestForm(forms.Form):
    text = forms.CharField()


@pytest.mark.django_db
class TestRenderCommentFormResponseService:

    def test_returns_response_with_hx_trigger(
        self,
        post_comment_factory,
        post_factory,
        user,
        other_user
    ):
        request = RequestFactory().get("/")

        form = CommentTestForm()

        post = post_factory(user=user)

        comment = post_comment_factory(
            post=post,
            is_approved=True,
            other_user=other_user
        )

        response = render_comment_form_response(
            request=request,
            form=form,
            comment=comment,
        )

        assert response.status_code == 200

        assert response["HX-Trigger"] == json.dumps(
            {"openCommentModal": True}
        )

        content = response.content.decode()

        assert str(comment.id) in content
