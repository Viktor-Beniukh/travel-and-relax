from django import template

register = template.Library()


@register.simple_tag
def querystring_with(request, **kwargs):
    """
    Return updated GET parameters as querystring.
    Usage: ?{% querystring_with request page=3 %}
    """
    params = request.GET.copy()

    for key, value in kwargs.items():
        if value is None:
            params.pop(key, None)
        else:
            params[key] = value

    qs = params.urlencode()
    return qs
