import logging

from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.urls import reverse

from apps.main.services.get_admin_utils import is_admin

logger = logging.getLogger(__name__)


def admin_required(view_func):
    @login_required
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not (is_admin(request.user)):
            logger.warning(
                f"User {request.user} attempted to access admin dashboard without permission."
            )
            messages.warning(
                request, "You do not have permission to access admin dashboard."
            )
            return redirect(reverse("main:home"))

        return view_func(request, *args, **kwargs)

    return _wrapped_view
