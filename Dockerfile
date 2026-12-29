FROM node:24-bookworm-slim AS styles
WORKDIR /build
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY assets/ assets/
COPY handbook/templates/ handbook/templates/
COPY handbook/static/handbook/reader.js handbook/static/handbook/
RUN npm run build

FROM python:3.12-slim-bookworm
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    SQLITE_PATH=/data/db.sqlite3 \
    PORT=8000

COPY requirements.txt ./
RUN pip install --no-cache-dir --disable-pip-version-check -r requirements.txt
COPY manage.py entrypoint.sh ./
COPY config/ config/
COPY handbook/ handbook/
COPY --from=styles /build/handbook/static/handbook/app.css handbook/static/handbook/app.css

# Windows Git checkouts may use CRLF. Collect static files without production secrets.
RUN sed -i 's/\r$//' entrypoint.sh \
    && chmod 755 entrypoint.sh \
    && command -v setpriv \
    && mkdir -p /data \
    && python manage.py collectstatic --noinput

ENV DJANGO_DEBUG=0
EXPOSE 8000
ENTRYPOINT ["/app/entrypoint.sh"]
CMD ["serve"]
