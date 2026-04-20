import json

from django.contrib.auth import get_user_model
from django.shortcuts import render, get_object_or_404

from apps.admin_crm.decorators import admin_required
from apps.admin_crm.forms import UserEditRole
from apps.admin_crm.services.htmx_crm_utils import render_crm_with_htmx

User = get_user_model()


@admin_required
def admin_dashboard_view(request):
    context = {
        "title": "Travel & Relax - Admin Dashboard"
    }

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/dashboard.html",
        context=context
    )


@admin_required
def all_users_view(request):
    persons = User.objects.select_related("profile")

    context = {
        "title": "Travel & Relax - All Users",
        "persons": persons
    }

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/all_users.html",
        context=context
    )


@admin_required
def edit_user_role_view(request, person_id):
    person = get_object_or_404(User, id=person_id)

    if request.method == "POST":
        form = UserEditRole(request.POST, instance=person)
        if form.is_valid():
            form.save()

            response = render(
                request=request,
                template_name="apps/admin_crm/partials/person_role_td.html",
                context={"person": person},
            )

            response["HX-Trigger"] = json.dumps({
                "roleUpdated": {
                    "person_id": person.id,
                    "text": person.role or ""
                }
            })

            return response
        else:
            # The shape is not valid, you can turn the shape with caresses
            response = render(
                request=request,
                template_name="apps/admin_crm/partials/edit_role_form.html",
                context={"form": form, "person": person},
            )
            response["HX-Trigger"] = json.dumps({"openRoleModal": True})
            return response

    form = UserEditRole(instance=person)

    response = render(
        request=request,
        template_name="apps/admin_crm/partials/edit_role_form.html",
        context={"form": form, "person": person},
    )
    response["HX-Trigger"] = json.dumps({"openRoleModal": True})
    return response
