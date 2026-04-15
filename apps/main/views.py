import json
import logging

from smtplib import SMTPException

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ImproperlyConfigured
from django.core.mail import send_mail, BadHeaderError
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.template.loader import render_to_string
from django.template.response import TemplateResponse
from django.urls import reverse_lazy

from apps.main.forms import ContactForm, ReviewForm
from apps.main.services.cached_reviews import get_cached_reviews
from apps.main.services.htmx_utils import render_with_htmx

logger = logging.getLogger(__name__)


def home_page_view(request):
    context = {
        "title": "Travel & Relax - Home"
    }

    return render_with_htmx(
        request=request, template_name="apps/main/home.html", context=context
    )


def about_view(request):
    context = {
        "title": "Travel & Relax - About Us",
        "page_name": "About Us"
    }

    return render_with_htmx(
        request=request, template_name="apps/main/about.html", context=context
    )


def blog_view(request):
    context = {
        "title": "Travel & Relax - Blog",
        "page_name": "Blog"
    }

    return render_with_htmx(
        request=request, template_name="apps/main/blog.html", context=context
    )


def contact_view(request):
    form = ContactForm()

    email_sender = settings.DEFAULT_FROM_EMAIL
    email_recipient = settings.EMAIL_RECIPIENT

    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data["name"]
            email_client = form.cleaned_data["email"]
            subject = form.cleaned_data["subject"]
            message = form.cleaned_data["message"]

            if email_client:
                message += f"\n\nContact email: {email_client}"

            try:
                send_mail(
                    subject,
                    f"Message from {name}:\n\n{message}",
                    email_sender,
                    [email_recipient],
                )
                messages.success(request, "Your message has been sent successfully!")
                form = ContactForm()

            except (BadHeaderError, SMTPException, ImproperlyConfigured) as e:
                logger.exception(f"Mail sending error: {e}")
                messages.error(
                    request,
                    "An error occurred while sending the message. Please try again later."
                )

        html = render_to_string(
            request=request,
            template_name="apps/main/partials/contact_form.html",
            context={"form": form}
        )
        return HttpResponse(html)

    context = {
        "form": form,
        "title": "Travel & Relax - Contact",
        "page_name": "Contact"
    }

    return render_with_htmx(
        request=request, template_name="apps/main/contact.html", context=context
    )


def reviews_view(request):
    reviews = get_cached_reviews()

    context = {
        "title": "Travel & Relax - Reviews",
        "page_name": "Reviews",
        "reviews": reviews
    }

    return render_with_htmx(
        request=request, template_name="apps/main/reviews.html", context=context
    )


@login_required
def create_review_view(request):
    form = ReviewForm(request.POST or None)

    if request.method == "POST":

        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.save()

            if request.htmx:
                response = HttpResponse(status=204)
                response["HX-Trigger"] = json.dumps({
                    "reviewCreated": None,
                    "showReviewMessage": {
                        "level": "info",
                        "text": "Review successfully added."
                    }
                })
                return response

            return redirect(reverse_lazy("main:reviews"))
        else:
            if request.htmx:
                return render(
                    request=request,
                    template_name="apps/main/partials/create_review_form.html",
                    context={"form": form}
                )

    context = {
        "form": form,
        "title": "Travel & Relax - Reviews",
        "page_name": "Reviews"
    }

    if request.htmx:
        return render(
            request=request,
            template_name="apps/main/partials/create_review_form.html",
            context=context
        )

    return render_with_htmx(
        request=request, template_name="apps/main/reviews.html", context=context
    )


def navbar_partial_view(request):
    return render(request=request, template_name="includes/navbar.html")


def message_partial_view(request):
    return render(request=request, template_name="includes/notifications.html")


def reviews_partial_view(request):
    reviews = get_cached_reviews()

    return TemplateResponse(
        request=request,
        template="apps/main/partials/review_info_block.html",
        context={"reviews": reviews}
    )
