from django import template

register = template.Library()


@register.filter
def star_range(value):
    try:
        return range(int(value))
    except:
        return range(0)


@register.filter
def minus(value, arg):
    return value - int(arg)
