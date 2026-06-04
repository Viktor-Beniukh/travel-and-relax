FROM python:3.11-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_ENV=production \
    PATH="/root/.local/bin:$PATH"

COPY --from=ghcr.io/astral-sh/uv:0.6.6 /uv /uvx /bin/

COPY ./pyproject.toml ./uv.lock* ./.python-version /code/

WORKDIR /code

# System Packages
RUN apt-get update \
    && apt-get -y install --no-install-recommends libpq-dev gcc postgresql-client \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Create user and rights
RUN adduser --disabled-password --home /home/django-user django-user \
    && mkdir -p /home/django-user/.cache/uv /code/ /code/logs /code/media /code/staticfiles \
    && chown -R django-user:django-user /home/django-user /code/ /code/logs /code/media /code/staticfiles \
    && chmod -R 755 /code/ /code/logs /code/media /code/staticfiles


RUN uv sync --frozen --no-cache

COPY --chown=django-user:django-user . /code/
COPY --chown=django-user:django-user ./entrypoint.sh /code/

RUN chmod +x /code/entrypoint.sh

EXPOSE 8000

USER django-user

ENTRYPOINT ["/code/entrypoint.sh"]
