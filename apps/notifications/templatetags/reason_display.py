from django import template


register = template.Library()


@register.filter
def refund_reason_display(value):
    mapping = {
        "early_cancellation": "Early cancellation",
        "late_cancellation": "Late cancellation",
        "force_majeure": "Force majeure",
        "manual": "Manual",
    }
    return mapping.get(value, value)
