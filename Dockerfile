FROM python:3.13-slim-trixie AS base

# Build-time AND runtime. Compose's `environment:` only exists at runtime, so
# anything a RUN needs has to live here.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_CACHE_DIR=/tmp/cache/uv \
    # Outside /app: compose bind-mounts the repository there, which would
    # otherwise hide the interpreter's own environment.
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:$PATH"

COPY --from=ghcr.io/astral-sh/uv:0.12.7 /uv /usr/local/bin/uv
RUN apt-get update \
    && apt-get install --no-install-recommends --assume-yes curl \
    && apt clean

# Non-root user, CREATED here so every derived image inherits it.
RUN useradd --create-home --uid 1001 --user-group app \
    && install -d -o app -g app /app /opt/venv /opt/static
WORKDIR /app

FROM base AS deps

COPY pyproject.toml uv.lock ./
# Cache the uv sync step so that we don't have to re-download dependencies every time we build the image.
RUN --mount=type=cache,target=/tmp/cache/uv \
    uv sync --frozen --no-dev --no-install-project

FROM deps AS runtime

COPY --chown=app:app manage.py ./
COPY --chown=app:app padam_django ./padam_django

# Collected at build time, never at start-up: an image that prepares itself
# when it boots fails differently on every restart, and twice at once behind a
# load balancer.
#
# collectstatic imports the settings module, which refuses to boot without a
# secret and a database URL. Both are supplied INLINE on this RUN: throwaway
# values needed only to satisfy the import, which never reach the image
# environment and never appear in the image history the way an ARG would. No
# database is contacted — collectstatic opens no connection.
RUN DJANGO_SECRET_KEY=build-only-never-used \
    DATABASE_URL=postgresql://build:build@localhost:5432/build \
    python manage.py collectstatic --noinput --clear \
    && chown -R app:app /opt/static

# Everything after this point runs unprivileged, as `docker.md` requires.
USER app

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD ["curl", "-f", "http://localhost:8000/admin/login/"]

CMD ["gunicorn", "padam_django.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3", "--timeout", "30", "--access-logfile", "-", "--error-logfile", "-"]
