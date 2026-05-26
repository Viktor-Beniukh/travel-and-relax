from django.urls import reverse, reverse_lazy
from django.utils.http import url_has_allowed_host_and_scheme


def get_success_url(request):
    redirect_to = request.POST.get("next", "").strip()

    if redirect_to and url_has_allowed_host_and_scheme(
        url=redirect_to,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        if redirect_to != reverse("users:logout"):
            return redirect_to

    return reverse_lazy("main:home")
