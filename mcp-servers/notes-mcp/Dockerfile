# =====================================================================================
# mcp-servers/notes-mcp/Dockerfile
# PURPOSE: container image for our notes MCP server, run behind the Docker MCP Gateway.
# MILESTONE: M4. Status: SCAFFOLD — untested.
# LEARN FIRST: multi-stage builds, non-root users, MCP transports in containers (ROADMAP M4).
# CONTENTS TO IMPLEMENT / VERIFY:
#   builder: uv sync --no-dev into /app/.venv
#   runtime: non-root user (uid 10001), /data volume for NOTES_DB_PATH=/data/notes.db,
#     NOTES_TRANSPORT=http (streamable HTTP) on port 8000 — OR stdio if the gateway launches it
#     as a catalog-style server. Decide in M4 after reading the gateway docs; record in
#     gateway/README.md.
# EDGE CASES & SAFETY: no secrets needed; no outbound network needed (could run with network
#   restricted to the gateway); read-only root filesystem except /data (M8).
# TESTS: docker build in CI (docker-build.yaml); integration test via the gateway (M4).
# REFERENCES: Docker docs "Multi-stage builds"; uv docs "Using uv in Docker"; FastMCP docs
#   "Running Your Server"; Docker docs "MCP Gateway".
# =====================================================================================

FROM python:3.12-slim AS builder
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy
COPY pyproject.toml uv.lock* CLAUDE.md ./
RUN uv sync --no-dev --no-install-project
COPY src ./src
RUN uv sync --no-dev

FROM python:3.12-slim AS runtime
WORKDIR /app
RUN useradd --uid 10001 --create-home app && mkdir -p /data && chown app /data
COPY --from=builder /app /app
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1 \
    NOTES_DB_PATH=/data/notes.db NOTES_TRANSPORT=http NOTES_HOST=0.0.0.0 NOTES_PORT=8000
USER app
EXPOSE 8000
CMD ["notes-mcp"]
