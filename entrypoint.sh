#!/bin/sh
set -eu

# Accept Docker --env-file or a single secret mounted at /app/.env.
# Read literal KEY=value pairs without executing shell code.
if [ -f /app/.env ] && [ -r /app/.env ]; then
    cr=$(printf '\r')
    while IFS= read -r line || [ -n "$line" ]; do
        line=${line%"$cr"}
        case "$line" in
            ''|'#'*) continue ;;
            DJANGO_DEBUG=*|DJANGO_SECRET_KEY=*|DJANGO_ALLOWED_HOSTS=*|SQLITE_PATH=*|PORT=*|HSTS_INCLUDE_SUBDOMAINS=*|HSTS_PRELOAD=*)
                export "$line" ;;
            *) echo "Invalid or unknown setting in /app/.env" >&2; exit 1 ;;
        esac
    done < /app/.env
fi

: "${DJANGO_SECRET_KEY:?Set DJANGO_SECRET_KEY in the runtime secret}"
: "${DJANGO_ALLOWED_HOSTS:?Set DJANGO_ALLOWED_HOSTS to the public hostname}"
if [ "${DJANGO_DEBUG:-0}" != 0 ]; then
    echo "Use DJANGO_DEBUG=0 for this deployment." >&2
    exit 1
fi

# A new volume may be owned by root. Run both Django and Waitress unprivileged.
if [ "$(id -u)" = 0 ]; then
    chown -h 10001:10001 /data
    if [ -f /data/db.sqlite3 ]; then chown -h 10001:10001 /data/db.sqlite3; fi
    exec setpriv --reuid=10001 --regid=10001 --clear-groups /app/entrypoint.sh "$@"
fi

if [ "${1:-serve}" = serve ]; then
    python manage.py migrate --noinput
    exec waitress-serve --listen="0.0.0.0:${PORT:-8000}" --url-scheme=https config.wsgi:application
fi

# One-off commands, e.g. /app/entrypoint.sh python manage.py createsuperuser
exec "$@"
