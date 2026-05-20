import logging

from django.contrib import auth, messages
from django.contrib.auth import get_user_model, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import (
    PasswordResetForm,
    SetPasswordForm,
    PasswordChangeForm
)
from django.contrib.auth.tokens import default_token_generator
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.utils.http import urlsafe_base64_decode

from apps.blog.models import Post
from apps.booking.models import Booking
from apps.main.services.htmx_utils import render_with_htmx
from apps.pricing.services.get_prices import get_currency_symbol
from apps.users.forms import (
    UserRegisterForm,
    UserLoginForm,
    UserUpdateForm,
    ProfileUpdateForm
)
from apps.users.models import Profile
from apps.users.services.success_url import get_success_url

logger = logging.getLogger(__name__)

User = get_user_model()


def register_view(request):
    form = UserRegisterForm(request.POST or None)
    success_url = reverse_lazy("main:home")

    if request.method == "POST":
        if form.is_valid():
            user = form.save()
            auth.login(request, user)
            messages.success(
                request, f"{user.username}, you have successfully registered."
            )

            # HTMX
            if request.htmx:
                context = {
                    "title": "Travel & Relax - Home",
                }

                return render_with_htmx(
                    request=request,
                    template_name="apps/main/home.html",
                    context=context,
                    push_url=success_url,
                    full_page_on_htmx=True,
                )

            # Normal request
            return redirect(success_url)

        # ❌ form invalid
        else:
            logger.error(f"Registration error: {form.errors}")
            messages.error(
                request, "There was an error with your registration. Please try again."
            )

    # GET or invalid form
    context = {
        "title": "Travel & Relax - Register",
        "page_name": "Register",
        "form": form,
    }

    return render_with_htmx(
        request=request,
        template_name="apps/users/auth/register.html",
        context=context
    )


def login_view(request):
    form = UserLoginForm(request, data=request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            user = form.get_user()
            auth.login(request, user)

            messages.success(
                request, f"Welcome {user.username} to our travel website"
            )

            success_url = get_success_url(request)

            # HTMX
            if request.htmx:
                response = HttpResponse()
                response["HX-Redirect"] = success_url
                return response

            return redirect(success_url)

        # ❌ invalid form
        logger.error(f"Login error: {form.errors}")
        messages.error(
            request,
            "Invalid email or password. Please check your credentials and try again.",
        )

    context = {
        "title": "Travel & Relax - Login",
        "page_name": "Login",
        "form": form,
    }

    return render_with_htmx(
        request=request,
        template_name="apps/users/auth/login.html",
        context=context,
    )


@login_required
def logout_view(request):
    success_url = reverse_lazy("main:home")
    username = request.user.username
    auth.logout(request)

    messages.success(request, f"{username}, you logged out successfully.")

    if request.htmx:
        context = {
            "title": "Travel & Relax - Home",
        }

        return render_with_htmx(
            request=request,
            template_name="apps/main/home.html",
            context=context,
            push_url=success_url,
            full_page_on_htmx=True,
        )

    return redirect(success_url)


@login_required
def profile_view(request):
    profile, created = Profile.objects.get_or_create(user=request.user)

    context = {
        "title": "Travel & Relax - Profile",
        "page_name": "Profile",
        "profile": profile,
        "currency": get_currency_symbol(),
    }
    return render_with_htmx(
        request=request,
        template_name="apps/users/profile.html",
        context=context
    )


@login_required
def user_bookings_view(request):
    status = request.GET.get("status", "all")

    bookings_qs = (
        Booking.objects
        .filter(user=request.user)
        .select_related("room", "room__hotel", "room__hotel__destination")
        .order_by("-created_at")
    )

    # 🔹 filter by status
    if status != "all":
        bookings_qs = bookings_qs.filter(status=status)

    paginator = Paginator(bookings_qs, 5)  # 5 on page
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "bookings": page_obj,
        "currency": get_currency_symbol(),
        "status": status,
    }

    return render(
        request=request,
        template_name="apps/users/partials/profile_bookings.html",
        context=context
    )


@login_required
def user_posts_view(request):

    posts_qs = (
        Post.objects
        .filter(owner=request.user)
        .select_related("owner")
        .order_by("-published_at")
    )

    paginator = Paginator(posts_qs, 5)  # 5 on page
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "posts": page_obj,
    }

    return render(
        request=request,
        template_name="apps/users/partials/profile_posts.html",
        context=context
    )


@login_required
def edit_user_view(request):
    user = request.user
    profile, _ = Profile.objects.get_or_create(user=user)

    if request.method == "POST":
        form = UserUpdateForm(request.POST, instance=user)

        if form.is_valid():
            form.save()

            # 🔥 Return two blocks AT ONCE
            return render(
                request=request,
                template_name="apps/users/partials/profile_update_oob.html",
                context={"profile": profile, "user": user}
            )
    else:
        form = UserUpdateForm(instance=user)

    return render(
        request=request,
        template_name="apps/users/partials/edit_user_form.html",
        context={"form": form}
    )


@login_required
def edit_profile_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if form.is_valid():
            form.save()

            return render(
                request=request,
                template_name="apps/users/partials/profile_update_oob.html",
                context={"profile": profile, "user": request.user}
            )
    else:
        form = ProfileUpdateForm(instance=profile)

    return render(
        request=request,
        template_name="apps/users/partials/edit_profile_form.html",
        context={"form": form}
    )


@login_required
def password_change_view(request, pk):
    user = request.user
    success_url = reverse_lazy("users:password_success")
    form = PasswordChangeForm(user, request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)

            messages.success(request, "Password changed successfully.")

            if request.htmx:
                context = {
                    "title": "Travel & Relax - Change Password",
                    "page_name": "Change Password",
                }

                return render_with_htmx(
                    request=request,
                    template_name="apps/users/password_change_done.html",
                    context=context,
                    push_url=success_url,
                )

            return redirect(success_url)

    context = {
        "title": "Travel & Relax - Change Password",
        "page_name": "Change Password",
        "form": form
    }

    return render_with_htmx(
        request=request,
        template_name="apps/users/password_change_form.html",
        context=context
    )


@login_required
def password_success_view(request):
    context = {
        "title": "Travel & Relax - Change Password",
        "page_name": "Change Password",
    }

    return render_with_htmx(
        request=request,
        template_name="apps/users/password_change_done.html",
        context=context
    )


def password_reset_view(request):
    form = PasswordResetForm(request.POST or None)
    success_url = reverse_lazy("users:password_reset_done")

    if request.method == "POST":
        if form.is_valid():
            form.save(
                request=request,
                email_template_name="apps/users/auth/password_reset_email.txt",
                html_email_template_name="apps/users/auth/password_reset_email.html",
            )

            if request.htmx:
                context = {
                    "title": "Travel & Relax - Reset Password",
                    "page_name": "Reset Password",
                }

                return render_with_htmx(
                    request=request,
                    template_name="apps/users/auth/password_reset_done.html",
                    context=context,
                    push_url=success_url,
                )

            return redirect(success_url)

    context = {
        "title": "Travel & Relax - Reset Password",
        "page_name": "Reset Password",
        "form": form
    }

    return render_with_htmx(
        request=request,
        template_name="apps/users/auth/password_reset_form.html",
        context=context
    )


def password_reset_done_view(request):
    context = {
        "title": "Travel & Relax - Reset Password Done",
        "page_name": "Reset Password",
    }

    return render_with_htmx(
        request=request,
        template_name="apps/users/auth/password_reset_done.html",
        context=context
    )


def password_reset_confirm_view(request, uidb64, token):
    success_url = reverse_lazy("users:password_reset_complete")

    try:
        user_id = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=user_id)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user and default_token_generator.check_token(user, token):
        validlink = True

        if request.method == "POST":
            form = SetPasswordForm(data=request.POST, user=user)
            if form.is_valid():
                form.save()

                if request.htmx:
                    context = {
                        "title": "Travel & Relax - Password Reset Complete",
                        "page_name": "Password Reset Complete",
                    }

                    return render_with_htmx(
                        request=request,
                        template_name="apps/users/auth/password_reset_complete.html",
                        context=context,
                        push_url=success_url,
                    )

                return redirect(success_url)
        else:
            form = SetPasswordForm(user=user)
    else:
        validlink = False
        form = None

    context = {
        "title": "Travel & Relax - Password Confirm",
        "page_name": "Password Confirm",
        "validlink": validlink,
        "form": form,
        "uid": uidb64,
        "token": token,
    }

    return render_with_htmx(
        request=request,
        template_name="apps/users/auth/password_reset_confirm.html",
        context=context
    )


def password_reset_complete_view(request):
    context = {
        "title": "Travel & Relax - Password Complete",
        "page_name": "Password Complete",
    }

    return render_with_htmx(
        request=request,
        template_name="apps/users/auth/password_reset_complete.html",
        context=context
    )
