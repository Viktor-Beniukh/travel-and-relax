import pytest

from django.http import HttpRequest
from django.urls import reverse_lazy
from django.urls import reverse

from apps.users.services.success_url import get_success_url


@pytest.mark.django_db
def test_get_success_url_returns_next(rf):
    request = rf.post("/", {"next": "/dashboard/"})
    request.get_host = lambda: "testserver"
    request.is_secure = lambda: False

    url = get_success_url(request)

    assert url == "/dashboard/"


@pytest.mark.django_db
def test_get_success_url_invalid_host_fallback(rf):
    request = rf.post("/", {"next": "http://evil.com"})
    request.get_host = lambda: "testserver"
    request.is_secure = lambda: False

    url = get_success_url(request)

    assert url == reverse_lazy("main:home")


@pytest.mark.django_db
def test_get_success_url_blocks_logout(rf):
    request = rf.post("/", {"next": reverse("users:logout")})
    request.get_host = lambda: "testserver"
    request.is_secure = lambda: False

    url = get_success_url(request)

    assert url == reverse_lazy("main:home")


@pytest.mark.django_db
def test_get_success_url_no_next(rf):
    request = rf.post("/", {})
    request.get_host = lambda: "testserver"
    request.is_secure = lambda: False

    url = get_success_url(request)

    assert url == reverse_lazy("main:home")


@pytest.mark.django_db
def test_get_success_url_https_allowed(rf):
    request = rf.post("/", {"next": "/profile/"})
    request.get_host = lambda: "testserver"
    request.is_secure = lambda: True

    url = get_success_url(request)

    assert url == "/profile/"
