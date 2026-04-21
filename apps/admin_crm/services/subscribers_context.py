from django.core.paginator import Paginator

from apps.subscribers.models import Subscriber


def get_subscribers_context(request):
    subscribed_filter = request.GET.get("subscribed")
    page_number = request.GET.get("page", 1)

    subscribers = (
        Subscriber.objects.select_related("user")
        .order_by("-is_subscribed", "-date_at")
    )

    if subscribed_filter == "true":
        subscribers = subscribers.filter(is_subscribed=True)
    elif subscribed_filter == "false":
        subscribers = subscribers.filter(is_subscribed=False)

    paginator = Paginator(subscribers, 10)
    page_obj = paginator.get_page(page_number)

    return {
        "page_obj": page_obj,
        "subscribers": page_obj.object_list,
        "start_index": page_obj.start_index(),
        "subscribed_filter": subscribed_filter,
    }
