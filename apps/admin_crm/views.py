from django.shortcuts import render

from apps.admin_crm.decorators import admin_required
from apps.admin_crm.services.htmx_crm_utils import render_crm_with_htmx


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
