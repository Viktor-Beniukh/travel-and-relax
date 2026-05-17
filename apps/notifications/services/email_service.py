from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string

from apps.pricing.services.get_prices import get_currency_symbol


class BookingEmailService:
    @staticmethod
    def _send_email(
        *,
        booking,
        subject,
        html_template,
        text_template,
        extra_context=None,
    ):
        context = {
            "booking": booking,
            "currency": get_currency_symbol(),
            "travel_home_link": settings.HOME_URL,
            **(extra_context or {}),
        }

        text_content = render_to_string(
            template_name=text_template,
            context=context,
        )

        html_content = render_to_string(
            template_name=html_template,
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
    def send_booking_created_email(**kwargs):
        booking = kwargs["booking"]

        return BookingEmailService._send_email(
            booking=booking,
            subject=f"Booking #{booking.id} created",
            html_template="apps/notifications/emails/booking/booking_created.html",
            text_template="apps/notifications/emails/booking/booking_created.txt",
        )

    @staticmethod
    def send_booking_confirmed_email(**kwargs):
        booking = kwargs["booking"]

        return BookingEmailService._send_email(
            booking=booking,
            subject=f"Booking #{booking.id} confirmed",
            html_template="apps/notifications/emails/booking/booking_confirmed.html",
            text_template="apps/notifications/emails/booking/booking_confirmed.txt",
        )

    @staticmethod
    def send_refund_processed_email(**kwargs):
        refund_group = kwargs["refund_group"]

        return BookingEmailService._send_email(
            booking=refund_group.booking,
            subject=f"Refund processed for Booking #{refund_group.booking.id}",
            html_template="apps/notifications/emails/refund/refund_processed.html",
            text_template="apps/notifications/emails/refund/refund_processed.txt",
            extra_context={
                "refund_group": refund_group,
            }
        )

    @staticmethod
    def send_booking_reminder_check_in_email(**kwargs):
        booking = kwargs["booking"]

        return BookingEmailService._send_email(
            booking=booking,
            subject=f"Reminder check in for Booking #{booking.id}",
            html_template="apps/notifications/emails/booking/booking_reminder_check_in.html",
            text_template="apps/notifications/emails/booking/booking_reminder_check_in.txt",
        )
