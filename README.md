/* Travel & Relax */

```shell
stripe login
stripe version
stripe listen --forward-to http://localhost:8000/payments/webhook/stripe
stripe listen --forward-to http://127.0.0.1:8000/payments/webhook/stripe/
stripe listen --forward-to http://127.0.0.1:8000/refunds/webhook/stripe

stripe listen --events checkout.session.completed,payment_intent.succeeded,payment_intent.payment_failed,refund.updated --forward-to http://127.0.0.1:8000/payments/webhook/stripe/

stripe listen --events refund.updated --forward-to http://127.0.0.1:8000/payments/webhook/stripe/
```

stripe_account_id = acct_1MjNfGJxnePGJ0dK

```shell
celery -A travel_config worker -l INFO --pool=solo
celery -A travel_config beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
celery -A travel_config flower --address=127.0.0.1
```
