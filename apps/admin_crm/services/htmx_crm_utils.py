from django.shortcuts import render
from django.views.decorators.vary import vary_on_headers


@vary_on_headers("HX-Request")
def render_crm_with_htmx(
    request,
    template_name,
    context=None,
    *,
    push_url=None,
    redirect_url=None,
    full_page_on_htmx=False,
):
    """
    Renders a template for a htmx query or a full template depending on the type of query.
    """
    context = dict(context or {})

    if request.htmx and not full_page_on_htmx:
        response = render(
            request=request,
            template_name=template_name,
            context=context,
        )
    else:
        response = render(
            request=request,
            template_name="apps/admin_crm/includes/admin_crm_block.html",
            context={
                "template_htmx": template_name,
                **context,
            },
        )

    if push_url:
        response["HX-Push-Url"] = push_url

    if redirect_url:
        response["HX-Redirect"] = redirect_url

    return response
