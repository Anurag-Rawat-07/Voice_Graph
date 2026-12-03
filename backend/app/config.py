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


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Typed application settings loaded from environment variables."""
#
# from __future__ import annotations
#
# from functools import lru_cache
# from pathlib import Path
# from typing import Annotated
#
# from pydantic import Field, SecretStr, field_validator
# from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict
#
#
# # Settings: pydantic-settings reads each field from the env var with the same name
# # (case-insensitive): `planner_model` <- PLANNER_MODEL. Types are converted and validated,
# # so "10" becomes the int 10 and "abc" for an int fails at startup (fail loudly, early).
# #
# # Fields WITHOUT a default (model names, URLs, keys) are REQUIRED on purpose: we never
# # hard-code a provider. Fields WITH a default are safe limits you may override.
# class Settings(BaseSettings):
#     """All runtime configuration (see .env.example for every variable)."""
#
#     model_config = SettingsConfigDict(
#         env_file=".env", env_file_encoding="utf-8", extra="ignore", case_sensitive=False
#     )
#
#     # --- speech-to-text (Groq Whisper, OpenAI-compatible) ---
#     groq_api_key: SecretStr  # SecretStr prints as '**********' in repr() and logs
#     stt_base_url: str
#     stt_model: str
#     stt_timeout_s: float = 30.0
#     # --- LLMs (Groq / Cerebras / Ollama, all OpenAI-compatible) ---
#     llm_base_url: str
#     llm_api_key: SecretStr
#     planner_model: str
#     debugger_model: str
#     llm_timeout_s: float = 60.0
#     planner_prompt_version: str = "v1"
#     debugger_prompt_version: str = "v1"
#     planner_max_repairs: int = Field(default=2, ge=0, le=5)
#     planner_examples_path: Path = Path("../config/planner_examples.yaml")
#     # --- MCP ---
#     mcp_gateway_url: str
#     tools_allowlist_path: Path = Path("../config/tools_allowlist.yaml")
#     tool_catalog_ttl_s: int = 300
#     # --- storage / http ---
#     database_url: str
#     # NoDecode: read the raw string "a,b" and let our validator split it (instead of JSON).
#     cors_origins: Annotated[list[str], NoDecode] = []
#     log_level: str = "INFO"
#     # --- safety limits ---
#     max_audio_mb: int = Field(default=10, gt=0, le=25)
#     max_transcript_chars: int = Field(default=2000, gt=0, le=20_000)
#     max_steps: int = Field(default=15, gt=0, le=50)
#     max_run_seconds: int = Field(default=300, gt=0)
#     max_parallel_steps: int = Field(default=4, gt=0, le=16)
#     approval_timeout_s: float = Field(default=600.0, gt=0)
#
#     # field_validator runs BEFORE type conversion (mode="before"), so we receive the raw
#     # env string and turn "http://a, http://b" into ["http://a", "http://b"].
#     @field_validator("cors_origins", mode="before")
#     @classmethod
#     def split_origins(cls, value: object) -> object:
#         """Accept a comma-separated string as well as a list."""
#         if isinstance(value, str):
#             return [part.strip() for part in value.split(",") if part.strip()]
#         return value
#
#     @property
#     def max_audio_bytes(self) -> int:
#         """MAX_AUDIO_MB converted to bytes."""
#         return self.max_audio_mb * 1024 * 1024
#
#
# # get_settings: @lru_cache means Settings() (which reads env + .env) runs once per process.
# # FastAPI uses it as a dependency; tests call get_settings.cache_clear() or pass their own
# # Settings object to create_app().
# @lru_cache
# def get_settings() -> Settings:
#     """Return the cached Settings instance (FastAPI dependency)."""
#     return Settings()  # required values come from the environment / .env
