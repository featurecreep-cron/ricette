# syntax=docker/dockerfile:1

# Build the browser app. Node exists only in this stage; the runtime image has none.
FROM node:26-slim AS frontend
WORKDIR /src/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# Install the locked Python runtime dependencies into a virtual environment.
FROM python:3.14-slim AS python-deps
COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /usr/local/bin/uv
ENV UV_PROJECT_ENVIRONMENT=/opt/venv UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /src
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

FROM python:3.14-slim
ENV PATH=/opt/venv/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DJANGO_SETTINGS_MODULE=ricette.settings \
    RICETTE_SPA_DIR=/app/spa \
    RICETTE_DATA_DIR=/app/data \
    PORT=8000
RUN useradd --system --uid 10001 --user-group --no-create-home --home-dir /app ricette
WORKDIR /app
COPY --from=python-deps /opt/venv /opt/venv
COPY manage.py ./
COPY ricette ./ricette
COPY --from=frontend /src/frontend/dist ./spa
RUN PUBLIC_URL=http://build.invalid/ SECRET_KEY=build-only python manage.py collectstatic --noinput --verbosity 0
# The app's data volume mounts here: the generated secret key lives in it. A new named volume
# copies this directory's ownership, so the unprivileged user can write to it.
RUN mkdir /app/data && chown 10001:10001 /app/data && chmod 0700 /app/data
USER 10001:10001
EXPOSE 8000
# Waits for the database, applies migrations, logs the public URL, then execs gunicorn as PID 1.
ENTRYPOINT ["python", "manage.py", "start"]
