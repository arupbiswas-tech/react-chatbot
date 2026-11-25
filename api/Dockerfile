FROM python:3.12-slim

# uv from the official image, pinned (matches the version used locally)
COPY --from=ghcr.io/astral-sh/uv:0.13.7 /uv /usr/local/bin/uv

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    CHROMA_PATH=/data/chroma \
    HF_HOME=/data/hf

# Non-root user, plus mutable data dirs owned by it. Named volumes mounted on
# /data/* inherit this ownership the first time they are created.
RUN useradd --create-home --uid 1000 app \
    && mkdir -p /data/chroma /data/hf \
    && chown -R app:app /data

WORKDIR /app

# Dependencies first, so this layer is cached until pyproject.toml / uv.lock change
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --frozen --no-dev --no-install-project

COPY app ./app

USER app
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
