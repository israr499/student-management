# Python 3.12 is used by the image and the GitHub Actions test job.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    DATABASE_PATH=/data/students.db

WORKDIR /app

# Copy dependencies first, so Docker can reuse this layer after source edits.
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

# Run the web server as a dedicated non-root user. Docker copies this directory's
# initial content and ownership into the empty named volume on its first mount.
RUN groupadd --gid 10001 app \
    && useradd --uid 10001 --gid app --no-create-home app \
    && mkdir -p /data \
    && touch /data/.keep \
    && chown -R app:app /data

COPY --chown=app:app app/ ./app/
COPY --chown=app:app wsgi.py .

USER 10001:10001
EXPOSE 5000

# Python's standard library avoids needing curl in the runtime image.
HEALTHCHECK --interval=10s --timeout=3s --start-period=20s --retries=5 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/health', timeout=2)" || exit 1

# One worker keeps this small SQLite demonstration easy to reason about.
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "4", "--access-logfile", "-", "--error-logfile", "-", "wsgi:app"]
