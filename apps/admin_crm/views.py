import json

from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404
from django.template.loader import render_to_string

from apps.admin_crm.decorators import admin_required
from apps.admin_crm.forms import UserEditRole
from apps.admin_crm.services.htmx_crm_utils import render_crm_with_htmx
from apps.admin_crm.services.render_form_helper import render_role_form_response
from apps.admin_crm.services.reviews_context import get_reviews_context
from apps.admin_crm.services.subscribers_context import get_subscribers_context
from apps.main.models import Review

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
    persons = User.objects.select_related("profile").order_by("id")
    page_number = request.GET.get("page", 1)

    paginator = Paginator(persons, 10)
    page_obj = paginator.get_page(page_number)

    context = {
        "title": "Travel & Relax - All Users",
        "page_obj": page_obj,
        "persons": page_obj.object_list,
        "start_index": page_obj.start_index(),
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

        return render_role_form_response(
            request=request, form=form, person=person
        )

    form = UserEditRole(instance=person)

    return render_role_form_response(
        request=request, form=form, person=person
    )


@admin_required
def all_subscribers_view(request):
    context = get_subscribers_context(request=request)
    context["title"] = "Travel & Relax - All Subscribers"

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/all_subscribers.html",
        context=context
    )


@admin_required
def all_subscribers_view_partial(request):
    context = get_subscribers_context(request=request)

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/includes/subscriber_block.html",
        context=context
    )


@admin_required
def all_reviews_view(request):
    context = get_reviews_context(request=request)
    context["title"] = "Travel & Relax - All Reviews"

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/all_reviews.html",
        context=context
    )


@admin_required
def all_reviews_view_partial(request):
    context = get_reviews_context(request=request)

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/includes/review_block.html",
        context=context
    )


@admin_required
def mark_review_as_checked_view(request, review_id: int):
    """Toggles review checking (checked/unchecked)"""
    review = get_object_or_404(Review, id=review_id)

    if not review.is_checked:
        review.is_checked = True
        review.save(update_fields=["is_checked"])

    html = render_to_string(
        request=request,
        template_name="apps/admin_crm/partials/review_cell.html",
        context={"review": review},
    )

    return HttpResponse(html)

