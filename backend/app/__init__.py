# =====================================================================================
# PURPOSE: marks `app` as the VoiceGraph backend package. Intentionally (almost) empty.
# MILESTONE: M0.
# LEARN FIRST: Python packages and absolute imports (ROADMAP M0).
# CONTENTS TO IMPLEMENT: nothing; optionally `__version__` read from package metadata (M10).
# EDGE CASES & SAFETY: do not create objects or read settings at import time — import must be
#   side-effect free so tests can configure things first.
# TESTS: implicitly every test imports from here.
# REFERENCES: Python docs "Modules > Packages".
# =====================================================================================
"""VoiceGraph backend package."""
