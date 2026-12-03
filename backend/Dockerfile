# =====================================================================================
# backend/Dockerfile
# PURPOSE: build a small, non-root image for the FastAPI backend.
# MILESTONE: M1 (make it build and run in compose). Status: SCAFFOLD — untested.
# LEARN FIRST: multi-stage builds, layer caching, uv in Docker, non-root users (ROADMAP M1).
# CONTENTS TO IMPLEMENT / VERIFY:
#   stage "builder": python slim + uv; copy pyproject.toml + uv.lock first (cache), `uv sync
#     --frozen --no-dev --no-install-project`, then copy app/ and install the project.
#   stage "runtime": python slim; copy the .venv from builder; create user `app` (uid 10001);
#     /app/data owned by app (SQLite volume); USER app; EXPOSE 8000;
#     CMD uvicorn app.main:create_app --factory --host 0.0.0.0 --port 8000
# EDGE CASES & SAFETY: never COPY .env (secrets come from compose env_file at runtime); add a
#   .dockerignore in M1 (.venv, tests, caches); pin the Python minor version.
# TESTS: `docker build -t voicegraph-backend backend/` in CI (docker-build.yaml, M9);
#   compose healthcheck hits /api/health.
# REFERENCES: Docker docs "Multi-stage builds"; uv docs "Using uv in Docker".
# =====================================================================================

FROM python:3.12-slim AS builder
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy
COPY pyproject.toml uv.lock* CLAUDE.md ./
RUN uv sync --no-dev --no-install-project
COPY app ./app
RUN uv sync --no-dev

FROM python:3.12-slim AS runtime
WORKDIR /app
RUN useradd --uid 10001 --create-home app && mkdir -p /app/data && chown app /app/data
COPY --from=builder /app /app
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1
USER app
EXPOSE 8000
CMD ["uvicorn", "app.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]

# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: apply these changes when you reach the milestone in the header above.
# (untested) - check it against the current docs when you get to this milestone.
# =====================================================================================
# # backend/.dockerignore (M1) - keeps images small and secrets out:
# .venv
# __pycache__
# .pytest_cache
# .ruff_cache
# .mypy_cache
# tests
# data
# *.db
# .env
