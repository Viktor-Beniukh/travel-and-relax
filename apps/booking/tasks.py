from celery import shared_task

from apps.booking.services.tasks_services.process_booking_rules import (
    process_booking_rules_job
)


@shared_task
def process_booking_rules_task():
    return process_booking_rules_job()
