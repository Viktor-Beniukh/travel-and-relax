import json

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from apps.subscribers.models import Subscriber


@login_required
def subscribe_view(request):
    subscriber, _ = Subscriber.objects.get_or_create(user=request.user)

    if request.method == "POST":
        email = request.POST.get("email")

        # explicit toggle
        subscriber.is_subscribed = not subscriber.is_subscribed

        # allow email change ONLY when subscribing
        if subscriber.is_subscribed and email:
            subscriber.email = email

        subscriber.save()

        status = "subscribed" if subscriber.is_subscribed else "unsubscribed"

        message = (
            "You successfully subscribed!"
            if subscriber.is_subscribed
            else "You unsubscribed!"
        )

        response = render(
            request=request,
            template_name="includes/subscribe_form.html",
            context={"subscriber": subscriber}
        )

        response["HX-Trigger"] = json.dumps({
            "subscriptionChanged": {
                "status": status,
                "message": message
            }
        })
        return response

    return render(
        request=request,
        template_name="includes/subscribe_form.html",
        context={"subscriber": subscriber}
    )
