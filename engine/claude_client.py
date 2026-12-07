"""
engine/claude_client.py
=======================
HTTP client for an OpenAI-compatible LLM endpoint (default: freemodel.dev).

We use `requests` directly instead of the OpenAI SDK to avoid SDK parsing
issues with the non-standard SSE-style text/event-stream responses some of
these free endpoints return.

Features:
- Direct HTTP calls via requests (avoids OpenAI SDK SSE parsing bugs)
- Automatic retry with exponential backoff on transient errors
- Auth errors fail fast (no retry)

Note: the legacy name ``ClaudeClient`` is kept as an alias at the bottom of
this module for backward compatibility. The provider is NOT Anthropic Claude
by default — it is whatever LLM_BASE_URL / LLM_MODEL point at (see config.py).
"""

import time
import json
import logging
import requests

from engine.config import (
    LLM_API_KEY,
    LLM_BASE_URL,
    LLM_MODEL,
    LLM_TEMPERATURE,
    LLM_MAX_TOKENS,
    MAX_RETRIES,
    RETRY_BASE_DELAY,
)

logger = logging.getLogger(__name__)

CHAT_URL = f"{LLM_BASE_URL}/chat/completions"
HEADERS = {
    "Authorization": f"Bearer {LLM_API_KEY}",
    "Content-Type": "application/json",
}


class LLMClient:
    """HTTP client for an OpenAI-compatible chat-completions endpoint."""

    def __init__(self):
        logger.info("LLM client initialized — model: %s @ %s", LLM_MODEL, LLM_BASE_URL)

    def analyze(self, prompt: str) -> str:
        """
        Send `prompt` to the configured model and return the text response.

        The endpoint may return JSON wrapped in an SSE text/event-stream;
        we parse the raw text directly to extract the content.

        Raises:
            RuntimeError: if all retries are exhausted.
        """
        payload = {
            "model": LLM_MODEL,
            "temperature": LLM_TEMPERATURE,
            "max_tokens": LLM_MAX_TOKENS,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are a Research-to-Commercialization Intelligence analyst. "
                        "You return ONLY valid JSON objects — no markdown, no prose, no explanation."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
        }

        delay = RETRY_BASE_DELAY

        for attempt in range(1, MAX_RETRIES + 2):
            try:
                response = requests.post(
                    CHAT_URL,
                    headers=HEADERS,
                    json=payload,
                    timeout=120,    # 2-minute timeout for large outputs
                )

                if response.status_code == 401:
                    logger.error("Auth error 401 — check FREEMODEL_API_KEY in .env")
                    raise RuntimeError("freemodel.dev authentication error (401)")

                if response.status_code == 429:
                    raise _RateLimit("Rate limit 429")

                if response.status_code >= 500:
                    raise _ServerError(f"Server error {response.status_code}")

                response.raise_for_status()

                return self._extract_content(response.text)

            except RuntimeError:
                raise   # Auth errors — propagate immediately

            except (_RateLimit, _ServerError) as exc:
                if attempt > MAX_RETRIES:
                    raise RuntimeError(f"API error after {MAX_RETRIES} retries: {exc}") from exc
                logger.warning("Attempt %d/%d failed (%s). Retrying in %.0f s...", attempt, MAX_RETRIES, exc, delay)
                time.sleep(delay)
                delay *= 2

            except Exception as exc:
                if attempt > MAX_RETRIES:
                    raise RuntimeError(f"Unexpected error after {MAX_RETRIES} retries: {exc}") from exc
                logger.warning("Attempt %d/%d failed (%s). Retrying in %.0f s...", attempt, MAX_RETRIES, exc, delay)
                time.sleep(delay)
                delay *= 2

    @staticmethod
    def _extract_content(raw: str) -> str:
        """
        Parse text from the LLM response.

        The endpoint returns text/event-stream but the body is often the full
        JSON object as a raw string (not streamed chunks). Handle both cases:
          1. Raw JSON string (most common from freemodel.dev)
          2. SSE lines prefixed with 'data: '
        """
        text = raw.strip()

        # Case 1: SSE format with data: prefix
        if text.startswith("data:"):
            lines = [line for line in text.splitlines() if line.startswith("data:") and line != "data: [DONE]"]
            if lines:
                text = lines[-1][5:].strip()   # last data chunk

        # Parse JSON and extract content
        try:
            data = json.loads(text)
            choices = data.get("choices", [])
            if choices:
                return choices[0]["message"]["content"]
        except (json.JSONDecodeError, KeyError, IndexError, TypeError):
            pass

        # Last resort: return as-is if it looks like JSON (may be a direct response)
        if text.startswith("{") or text.startswith("["):
            return text

        raise RuntimeError(f"Could not extract content from response: {raw[:300]}")


class _RateLimit(Exception):
    pass

class _ServerError(Exception):
    pass


# Backward-compatible alias: older modules import ClaudeClient from here.
# The client is provider-agnostic; the name is retained only for compatibility.
ClaudeClient = LLMClient
