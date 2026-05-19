import json

from django.shortcuts import render


def render_comment_form_response(request, form, comment):
    response = render(
        request=request,
        template_name="apps/blog/partials/edit_comment_form.html",
        context={"form": form, "comment": comment},
    )
    response["HX-Trigger"] = json.dumps({"openCommentModal": True})
    return response
