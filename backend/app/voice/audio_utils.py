# =====================================================================================
# backend/app/voice/audio_utils.py
# PURPOSE: validate uploaded audio before spending time/money on transcription: size limit,
#   allowed content types, magic-byte sniffing, and optional ffmpeg conversion.
# MILESTONE: M2.
# LEARN FIRST: MIME types vs file signatures ("magic bytes"), webm/ogg/wav/mp3 containers,
#   running subprocesses safely with asyncio (ROADMAP M2).
#
# CONTENTS TO IMPLEMENT:
#   ALLOWED_CONTENT_TYPES: frozenset[str] = {"audio/webm", "audio/ogg", "audio/wav",
#       "audio/x-wav", "audio/mpeg", "audio/mp4", "audio/m4a"}   (strip ";codecs=opus" params)
#   class AudioValidationError(Exception): fields status_code (413|415|422) and message
#   def normalise_content_type(content_type: str | None) -> str
#       lower-case, drop parameters; None -> ""
#   def sniff_format(data: bytes) -> str | None
#       webm: starts with 1A 45 DF A3; ogg: b"OggS"; wav: b"RIFF"...b"WAVE"; mp3: b"ID3" or
#       0xFFFB; mp4/m4a: b"ftyp" at offset 4. Unknown -> None.
#   def validate_audio(data: bytes, content_type: str | None, max_bytes: int) -> str
#       empty -> 422; len > max_bytes -> 413; type not allowed -> 415; sniffed format disagrees
#       with declared type -> 415. Returns the normalised content type.
#   async def convert_to_wav(data: bytes, timeout_s: float = 20) -> bytes   (OPTIONAL)
#       only if the provider rejects a format; uses `ffmpeg -i pipe:0 -f wav -ac 1 -ar 16000
#       pipe:1` via asyncio.create_subprocess_exec (argument list, NEVER shell=True); raise
#       AudioValidationError(422) if ffmpeg missing/fails; kill on timeout.
#
# EDGE CASES & SAFETY: never trust the client's content-type alone; never write audio to disk
#   with a user-supplied filename; cap duration indirectly via size; ffmpeg input is untrusted —
#   keep the timeout and run without a shell.
# TESTS: tests/unit/test_audio_utils.py — exact boundary (== max OK, max+1 -> 413); empty -> 422;
#   "audio/webm;codecs=opus" accepted; text/plain -> 415; webm header with declared audio/wav ->
#   415; convert_to_wav skipped if ffmpeg absent.
# REFERENCES: MDN "MediaRecorder" and "Media container formats"; Python docs
#   "asyncio Subprocesses"; ffmpeg documentation "ffmpeg - Main options".
# =====================================================================================
"""Audio upload validation and optional conversion."""

from __future__ import annotations


class AudioValidationError(Exception):
    """Invalid upload. TODO(M2): status_code (413/415/422) and a user-friendly message."""


def normalise_content_type(content_type: str | None) -> str:
    """Lower-case a MIME type and drop parameters such as ';codecs=opus'."""
    raise NotImplementedError("Milestone M2")


def sniff_format(data: bytes) -> str | None:
    """Guess the container format from the first bytes; None if unknown."""
    raise NotImplementedError("Milestone M2")


def validate_audio(data: bytes, content_type: str | None, max_bytes: int) -> str:
    """Raise AudioValidationError if the clip is unusable; return the normalised content type."""
    raise NotImplementedError("Milestone M2")


async def convert_to_wav(data: bytes, timeout_s: float = 20.0) -> bytes:
    """Optional: convert audio to 16 kHz mono WAV with ffmpeg (no shell)."""
    raise NotImplementedError("Milestone M2 (optional)")


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Audio upload validation and optional conversion."""
#
# from __future__ import annotations
#
# import asyncio
# import shutil
#
# ALLOWED_CONTENT_TYPES = frozenset(
#     {
#         "audio/webm",
#         "audio/ogg",
#         "audio/wav",
#         "audio/x-wav",
#         "audio/mpeg",
#         "audio/mp4",
#         "audio/m4a",
#     }
# )
#
# # Which sniffed container formats are acceptable for each declared content type.
# FORMAT_FOR_TYPE = {
#     "audio/webm": "webm",
#     "audio/ogg": "ogg",
#     "audio/wav": "wav",
#     "audio/x-wav": "wav",
#     "audio/mpeg": "mp3",
#     "audio/mp4": "mp4",
#     "audio/m4a": "mp4",
# }
#
#
# class AudioValidationError(Exception):
#     """Invalid upload, with the HTTP status the API should return."""
#
#     def __init__(self, status_code: int, message: str) -> None:
#         """status_code is 413 (too large), 415 (wrong type) or 422 (empty / unusable)."""
#         super().__init__(message)
#         self.status_code = status_code
#         self.message = message
#
#
# # normalise_content_type: the browser sends "audio/webm;codecs=opus". We only care
# # about the part before ";" and compare in lower case.
# def normalise_content_type(content_type: str | None) -> str:
#     """Lower-case a MIME type and drop parameters such as ';codecs=opus'."""
#     if not content_type:
#         return ""
#     return content_type.split(";", 1)[0].strip().lower()
#
#
# # sniff_format: "magic bytes" = fixed bytes at the start of a file that identify its
# # format. We check them because the client's content-type header can lie.
# def sniff_format(data: bytes) -> str | None:
#     """Guess the container format from the first bytes; None if unknown."""
#     if data.startswith(b"\x1a\x45\xdf\xa3"):
#         return "webm"
#     if data.startswith(b"OggS"):
#         return "ogg"
#     if data.startswith(b"RIFF") and data[8:12] == b"WAVE":
#         return "wav"
#     if data.startswith(b"ID3") or data[:2] in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2"):
#         return "mp3"
#     if data[4:8] == b"ftyp":
#         return "mp4"
#     return None
#
#
# # validate_audio: check cheapest things first (empty, size), then type, then content.
# def validate_audio(data: bytes, content_type: str | None, max_bytes: int) -> str:
#     """Raise AudioValidationError if the clip is unusable; return the normalised content type."""
#     if not data:
#         raise AudioValidationError(422, "The recording is empty. Hold the button while speaking.")
#     if len(data) > max_bytes:
#         mb = max_bytes // (1024 * 1024)
#         raise AudioValidationError(413, f"Audio is larger than {mb} MB. Record a shorter clip.")
#     ctype = normalise_content_type(content_type)
#     if ctype not in ALLOWED_CONTENT_TYPES:
#         raise AudioValidationError(415, f"Unsupported audio type '{ctype or 'unknown'}'.")
#     sniffed = sniff_format(data)
#     if sniffed is not None and sniffed != FORMAT_FOR_TYPE[ctype]:
#         raise AudioValidationError(415, f"File content ({sniffed}) does not match '{ctype}'.")
#     return ctype
#
#
# # convert_to_wav (OPTIONAL): only needed if your STT provider rejects a format.
# # Uses create_subprocess_exec with an ARGUMENT LIST (no shell) so nothing in the audio
# # or file name can be interpreted as a command.
# async def convert_to_wav(data: bytes, timeout_s: float = 20.0) -> bytes:
#     """Optional: convert audio to 16 kHz mono WAV with ffmpeg (no shell)."""
#     ffmpeg = shutil.which("ffmpeg")
#     if ffmpeg is None:
#         raise AudioValidationError(422, "ffmpeg is not installed; cannot convert audio.")
#     proc = await asyncio.create_subprocess_exec(
#         ffmpeg,
#         "-loglevel",
#         "error",
#         "-i",
#         "pipe:0",
#         "-f",
#         "wav",
#         "-ac",
#         "1",
#         "-ar",
#         "16000",
#         "pipe:1",
#         stdin=asyncio.subprocess.PIPE,
#         stdout=asyncio.subprocess.PIPE,
#         stderr=asyncio.subprocess.PIPE,
#     )
#     try:
#         out, _ = await asyncio.wait_for(proc.communicate(data), timeout_s)
#     except asyncio.TimeoutError:
#         proc.kill()
#         raise AudioValidationError(422, "Audio conversion timed out.") from None
#     if proc.returncode != 0:
#         raise AudioValidationError(422, "Audio could not be converted.")
#     return out
