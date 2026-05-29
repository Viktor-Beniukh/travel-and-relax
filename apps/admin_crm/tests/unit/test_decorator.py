import pytest

from django.contrib.messages.storage.fallback import FallbackStorage
from django.http import HttpResponse

from apps.admin_crm.decorators import admin_required


@admin_required
def dummy_view(request):
    return HttpResponse("OK")


@pytest.mark.django_db
def test_admin_required_for_non_admin(rf, user):
    request = rf.get("/")

    request.user = user

    setattr(request, "session", {})
    setattr(request, "_messages", FallbackStorage(request))

    response = dummy_view(request)

    assert response.status_code == 302


@pytest.mark.django_db
def test_admin_required_allows_admin(rf, admin_user):
    request = rf.get("/")
    request.user = admin_user

    response = dummy_view(request)

    assert response.status_code == 200
    assert response.content == b"OK"
