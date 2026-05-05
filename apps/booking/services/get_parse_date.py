from django.utils.dateparse import parse_date


def safe_parse_date(value):
    if not value:
        return None
    return parse_date(value)
