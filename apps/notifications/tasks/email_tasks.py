from celery import shared_task

from apps.notifications.services.email_booking_jobs import (
    booking_created_email_job,
    booking_confirmed_email_job
)


@shared_task(
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 5},
)
def send_booking_created_email_task(booking_id: int):
    booking_created_email_job(booking_id=booking_id)


@shared_task(
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 5},
)
def send_booking_confirmed_email_task(booking_id: int):
    booking_confirmed_email_job(booking_id=booking_id)
