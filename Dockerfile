FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY manage.py ./
COPY config ./config
COPY survey ./survey

# Static files are baked into the image; WhiteNoise serves them.
RUN python manage.py collectstatic --noinput \
    && useradd --system --no-create-home app \
    && mkdir -p /var/cache/zesa-tiles && chown app /var/cache/zesa-tiles
USER app

EXPOSE 8000

# Apply migrations, then hand over to gunicorn.
CMD ["sh", "-c", "python manage.py migrate --noinput && exec gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers ${GUNICORN_WORKERS:-3} --worker-tmp-dir /dev/shm --access-logfile -"]
