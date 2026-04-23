from django.utils.text import slugify


def generate_unique_slug(model, value, slug_field="slug", queryset=None):
    slug = slugify(value)
    unique_slug = slug
    counter = 1

    if queryset is None:
        queryset = model.objects.all()

    while queryset.filter(**{slug_field: unique_slug}).exists():
        unique_slug = f"{slug}-{counter}"
        counter += 1

    return unique_slug
