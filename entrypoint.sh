#!/bin/sh
set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

timestamp() {
  date +"[%Y-%m-%d %H:%M:%S]"
}

log() {
  echo -e "${GREEN}$(timestamp) $1${NC}"
}

log_warn() {
  echo -e "${YELLOW}$(timestamp) $1${NC}"
}

log "🚀 Starting entrypoint script..."

cd /code/ || exit 1

echo "📦 Running migrations..."

# Running migrations
uv run python manage.py migrate

echo "🧹 Collecting static files..."

# Static File Collection
uv run python manage.py collectstatic --no-input

log "🔥 Starting Gunicorn server..."
exec uv run gunicorn travel_config.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers 3 \
    --timeout 120 \
    --access-logfile - \
    --error-logfile -
