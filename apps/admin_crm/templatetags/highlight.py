import re

from django import template
from django.utils.safestring import mark_safe
from django.utils.html import escape

register = template.Library()


@register.filter
def highlight(text, search):
    if not text or not search:
        return text

    text = escape(text)
    pattern = re.compile(re.escape(search), re.IGNORECASE)

    highlighted = pattern.sub(
        lambda m: f"<mark>{m.group(0)}</mark>",
        text
    )

    return mark_safe(highlighted)
