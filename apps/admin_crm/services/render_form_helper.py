import json

from django.shortcuts import render


def render_role_form_response(request, form, person):
    response = render(
        request=request,
        template_name="apps/admin_crm/partials/edit_role_form.html",
        context={"form": form, "person": person},
    )
    response["HX-Trigger"] = json.dumps({"openRoleModal": True})
    return response
