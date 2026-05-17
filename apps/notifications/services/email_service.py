from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string

from apps.pricing.services.get_prices import get_currency_symbol


class BookingEmailService:
    @staticmethod
    def send_booking_created_email(booking):
        subject = f"Booking #{booking.id} created"

        context = {
            "booking": booking,
            "currency": get_currency_symbol(),
            "travel_home_link": settings.HOME_URL,
        }

        text_content = render_to_string(
            template_name="apps/notifications/emails/booking/booking_created.txt",
            context=context,
        )

        html_content = render_to_string(
            template_name="apps/notifications/emails/booking/booking_created.html",
            context=context,
        )

        email = EmailMultiAlternatives(
            subject=subject,
            body=text_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[booking.customer_email],
        )

        email.attach_alternative(html_content, "text/html")

        email.send()

    @staticmethod
    def send_booking_confirmed_email(booking):
        subject = f"Booking #{booking.id} confirmed"

        context = {
            "booking": booking,
            "currency": get_currency_symbol(),
            "travel_home_link": settings.HOME_URL,
        }

        text_content = render_to_string(
            template_name="apps/notifications/emails/booking/booking_confirmed.txt",
            context=context,
        )

        html_content = render_to_string(
            template_name="apps/notifications/emails/booking/booking_confirmed.html",
            context=context,
        )

        email = EmailMultiAlternatives(
            subject=subject,
            body=text_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[booking.customer_email],
        )

        email.attach_alternative(html_content, "text/html")
        email.send()
