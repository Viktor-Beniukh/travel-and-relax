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


def render_country_form_response(request, form, country):
    response = render(
        request=request,
        template_name="apps/admin_crm/partials/edit_country_form.html",
        context={"form": form, "country": country},
    )
    response["HX-Trigger"] = json.dumps({"openCountryModal": True})
    return response


def render_amenity_form_response(request, form, amenity):
    response = render(
        request=request,
        template_name="apps/admin_crm/partials/edit_amenity_form.html",
        context={"form": form, "amenity": amenity},
    )
    response["HX-Trigger"] = json.dumps({"openAmenityModal": True})
    return response


def render_destination_form_response(request, form, destination):
    response = render(
        request=request,
        template_name="apps/admin_crm/partials/edit_destination_form.html",
        context={"form": form, "destination": destination},
    )
    response["HX-Trigger"] = json.dumps({"openDestinationModal": True})
    return response
