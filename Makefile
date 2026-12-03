# =====================================================================================
# Makefile
# PURPOSE: one short command for every common task, so README, CI and agents use the same entry
#   points. Keep README "Commands" in sync with this file (CLAUDE.md rule).
# MILESTONE: M0 (setup, lint, test, clean work now); M1 (dev, up, down, logs, fmt);
#   M4 (gateway); M9 (test-e2e).
# LEARN FIRST: Make targets, .PHONY, recipes run in a shell per line (see ROADMAP M0/M1).
# CONTENTS:
#   setup     install Python deps for backend + notes-mcp (and frontend deps once package.json exists)
#   dev       run backend (uvicorn --reload) and frontend (vite) locally without Docker
#   up/down   start/stop the compose stack;  logs  follow compose logs
#   lint      ruff + format check + mypy for Python projects; eslint once the frontend exists
#   test      unit tests (mocked providers only)
#   test-e2e  Playwright e2e with mocked providers
#   fmt       auto-format
#   gateway   start the Docker MCP Gateway locally (see gateway/README.md)
#   clean     remove caches and build output — NEVER volumes or databases
# EDGE CASES & SAFETY: no target deletes Docker volumes or *.db files. No target pushes to git.
#   Targets that are not ready yet print "TBD - milestone Mx" and exit non-zero.
# TESTS: CI runs `make lint` and `make test` (M9).
# REFERENCES: GNU Make manual ("Phony Targets"), uv docs, Docker Compose CLI reference.
# =====================================================================================

BACKEND := backend
NOTES   := mcp-servers/notes-mcp
FRONTEND := frontend
HAS_FRONTEND := $(wildcard $(FRONTEND)/package.json)

.PHONY: help setup dev up down logs lint test test-e2e fmt gateway clean

help:
	@grep -E '^[a-z-]+:' Makefile | cut -d: -f1 | sort | tr '\n' ' '; echo

setup:
	cd $(BACKEND) && uv sync
	cd $(NOTES) && uv sync
ifneq ($(HAS_FRONTEND),)
	cd $(FRONTEND) && npm ci
endif

dev:
	@echo "TBD - milestone M1 (will run scripts/dev.sh)"; exit 1

up:
	@echo "TBD - milestone M1 (will run: docker compose up -d --build)"; exit 1

down:
	@echo "TBD - milestone M1 (will run: docker compose down)"; exit 1

logs:
	@echo "TBD - milestone M1 (will run: docker compose logs -f --tail=200)"; exit 1

lint:
	cd $(BACKEND) && uv run ruff check . && uv run ruff format --check . && uv run mypy app
	cd $(NOTES) && uv run ruff check . && uv run ruff format --check . && uv run mypy src
ifneq ($(HAS_FRONTEND),)
	cd $(FRONTEND) && npm run lint
endif

test:
	cd $(BACKEND) && uv run pytest
	cd $(NOTES) && uv run pytest
ifneq ($(HAS_FRONTEND),)
	cd $(FRONTEND) && npm run test -- --run
endif

test-e2e:
	@echo "TBD - milestone M9 (will run: cd frontend && npx playwright test)"; exit 1

fmt:
	cd $(BACKEND) && uv run ruff check . --fix && uv run ruff format .
	cd $(NOTES) && uv run ruff check . --fix && uv run ruff format .

gateway:
	@echo "TBD - milestone M4 (see gateway/README.md)"; exit 1

clean:
	find . -type d \( -name __pycache__ -o -name .pytest_cache -o -name .ruff_cache -o -name .mypy_cache \) -prune -exec rm -r {} +
	rm -r $(FRONTEND)/dist 2>/dev/null || true

# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: apply these changes when you reach the milestone in the header above.
# (untested) - check it against the current docs when you get to this milestone.
# =====================================================================================
# # Replace the "TBD" targets with these once their milestone is done (M1, M4, M9).
# # Each recipe line runs in its own shell, so `cd x && cmd` must stay on ONE line.
#
# dev:            ## M1: backend + frontend locally, no Docker (Ctrl+C stops both)
# 	./scripts/dev.sh
#
# up:             ## M1: build images and start the stack in the background
# 	docker compose up -d --build
#
# down:           ## M1: stop the stack (volumes, i.e. your data, are KEPT)
# 	docker compose down
#
# logs:           ## M1: follow the last 200 log lines of every service
# 	docker compose logs -f --tail=200
#
# gateway:        ## M4: only the MCP gateway + notes-mcp (useful for GATEWAY=1 tests)
# 	docker compose up -d --build mcp-gateway notes-mcp
#
# test-e2e:       ## M9: Playwright with every backend call mocked (no keys needed)
# 	cd $(FRONTEND) && npx playwright test
#
# seed:           ## M10: demo data (calls the local API only)
# 	./scripts/seed_demo.sh
