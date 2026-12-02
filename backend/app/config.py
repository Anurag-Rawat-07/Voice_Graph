# =====================================================================================
# backend/app/config.py
# PURPOSE: the ONE place that reads environment variables. Exposes a typed, validated `Settings`
#   object so no other module touches os.environ or hard-codes model names / URLs / keys.
# MILESTONE: M1.
# LEARN FIRST: pydantic-settings BaseSettings, SecretStr, field validators, lru_cache
#   (ROADMAP M1 "Learning prerequisites").
#
# CONTENTS TO IMPLEMENT:
#   class Settings(BaseSettings):
#     model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8",
#                                       extra="ignore", case_sensitive=False)
#     # --- speech-to-text ---
#     groq_api_key: SecretStr            # GROQ_API_KEY   (required from M2)
#     stt_base_url: str                  # STT_BASE_URL   OpenAI-compatible base URL
#     stt_model: str                     # STT_MODEL      Whisper model id
#     stt_timeout_s: float = 30.0        # STT_TIMEOUT_S
#     # --- LLMs (OpenAI-compatible: Groq / Cerebras / Ollama) ---
#     llm_base_url: str                  # LLM_BASE_URL
#     llm_api_key: SecretStr             # LLM_API_KEY (any non-empty string for Ollama)
#     planner_model: str                 # PLANNER_MODEL
#     debugger_model: str                # DEBUGGER_MODEL
#     llm_timeout_s: float = 60.0        # LLM_TIMEOUT_S
#     planner_prompt_version: str = "v1" # PLANNER_PROMPT_VERSION (see llm/prompts.py)
#     planner_max_repairs: int = 2       # PLANNER_MAX_REPAIRS
#     # --- MCP ---
#     mcp_gateway_url: str               # MCP_GATEWAY_URL (streamable HTTP endpoint)
#     tools_allowlist_path: Path         # TOOLS_ALLOWLIST_PATH (../config/tools_allowlist.yaml)
#     tool_catalog_ttl_s: int = 300      # TOOL_CATALOG_TTL_S
#     # --- storage / http ---
#     database_url: str                  # DATABASE_URL (sqlite:///...)
#     cors_origins: list[str]            # CORS_ORIGINS "a,b" -> ["a","b"] (field_validator)
#     log_level: str = "INFO"            # LOG_LEVEL
#     # --- safety limits ---
#     max_audio_mb: int = 10             # MAX_AUDIO_MB   (gt=0, le=25)
#     max_transcript_chars: int = 2000   # MAX_TRANSCRIPT_CHARS
#     max_steps: int = 15                # MAX_STEPS      (gt=0, le=50)
#     max_run_seconds: int = 300         # MAX_RUN_SECONDS
#     max_parallel_steps: int = 4        # MAX_PARALLEL_STEPS (executor semaphore)
#     @property max_audio_bytes -> int: max_audio_mb * 1024 * 1024
#
#   def get_settings() -> Settings  — @lru_cache; builds Settings() once. FastAPI dependency.
#     Tests call get_settings.cache_clear() or override the dependency.
#
#   NOTE: no defaults for model names and base URLs on purpose (free-first, provider-agnostic):
#   a missing value should fail loudly at startup with a clear pydantic error.
#
# EDGE CASES & SAFETY:
#   - Keys are SecretStr so they never appear in repr()/logs; call .get_secret_value() only at the
#     client factory.
#   - Settings for unused features (e.g. DEBUGGER_MODEL before M7) may be optional until then;
#     decide per milestone and update this header.
#   - Never print Settings in logs except via a redacted summary.
# TESTS: tests/unit/test_config.py — env vars parsed into the right types; CORS list splitting;
#   missing required var raises ValidationError; limits validated; secrets not in repr().
# REFERENCES: Pydantic docs "Settings Management"; Pydantic "SecretStr"; Python functools.lru_cache.
# =====================================================================================
"""Typed application settings loaded from environment variables."""

from __future__ import annotations

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """All runtime configuration. Field list: see the header comment. TODO(M1): declare fields."""


def get_settings() -> Settings:
    """Return the cached Settings instance (FastAPI dependency)."""
    raise NotImplementedError("Milestone M1")
