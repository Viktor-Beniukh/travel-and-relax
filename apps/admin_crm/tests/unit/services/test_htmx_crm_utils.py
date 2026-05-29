from unittest.mock import patch

from django.http import HttpResponse

from apps.admin_crm.services.htmx_crm_utils import render_crm_with_htmx


@patch("apps.admin_crm.services.htmx_crm_utils.render")
def test_render_crm_with_htmx_request(mock_render, rf):
    mock_render.return_value = HttpResponse()

    request = rf.get("/")
    request.htmx = True

    render_crm_with_htmx(
        request=request,
        template_name="test_template.html",
    )

    mock_render.assert_called_once_with(
        request=request,
        template_name="test_template.html",
        context={},
    )


@patch("apps.admin_crm.services.htmx_crm_utils.render")
def test_render_crm_with_regular_request(mock_render, rf):
    mock_render.return_value = HttpResponse()

    request = rf.get("/")
    request.htmx = False

    render_crm_with_htmx(
        request=request,
        template_name="test_template.html",
    )

    mock_render.assert_called_once()

    _, kwargs = mock_render.call_args

    assert kwargs["template_name"] == (
        "apps/admin_crm/includes/admin_crm_block.html"
    )

    assert kwargs["context"]["template_htmx"] == "test_template.html"


@patch("apps.admin_crm.services.htmx_crm_utils.render")
def test_render_crm_with_full_page_on_htmx(mock_render, rf):
    mock_render.return_value = HttpResponse()

    request = rf.get("/")
    request.htmx = True

    render_crm_with_htmx(
        request=request,
        template_name="test_template.html",
        full_page_on_htmx=True,
    )

    _, kwargs = mock_render.call_args

    assert kwargs["template_name"] == (
        "apps/admin_crm/includes/admin_crm_block.html"
    )


@patch("apps.admin_crm.services.htmx_crm_utils.render")
def test_render_crm_sets_push_url_header(mock_render, rf):
    mock_render.return_value = HttpResponse()

    request = rf.get("/")
    request.htmx = True

    response = render_crm_with_htmx(
        request=request,
        template_name="test.html",
        push_url="/crm/reviews/",
    )

    assert response["HX-Push-Url"] == "/crm/reviews/"


@patch("apps.admin_crm.services.htmx_crm_utils.render")
def test_render_crm_sets_redirect_header(mock_render, rf):
    mock_render.return_value = HttpResponse()

    request = rf.get("/")
    request.htmx = True

    response = render_crm_with_htmx(
        request=request,
        template_name="test.html",
        redirect_url="/crm/dashboard/",
    )

    assert response["HX-Redirect"] == "/crm/dashboard/"


@patch("apps.admin_crm.services.htmx_crm_utils.render")
def test_render_crm_sets_both_headers(mock_render, rf):
    mock_render.return_value = HttpResponse()

    request = rf.get("/")
    request.htmx = True

    response = render_crm_with_htmx(
        request=request,
        template_name="test_template.html",
        push_url="/crm/reviews/",
        redirect_url="/crm/dashboard/",
    )

    assert response["HX-Push-Url"] == "/crm/reviews/"
    assert response["HX-Redirect"] == "/crm/dashboard/"
