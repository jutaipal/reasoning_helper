"""Provider-agnostic long-context LLM adapters (Gemini, Anthropic, OpenAI-compatible).

Uses only Python's standard library for HTTP requests to avoid heavy SDK lock-in.
"""

from __future__ import annotations

import abc
import json
import os
import re
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any


import time

DEFAULT_MODELS: dict[str, str] = {
    "gemini": "gemini-3.5-flash-lite",
    "anthropic": "claude-sonnet-4-6",
    "openai": "gpt-5.4",
    "heuristic": "offline-heuristic-v1",
}

DEFAULT_CONTEXT_LIMITS: dict[str, int] = {
    "gemini": 900_000,
    "anthropic": 180_000,
    "openai": 120_000,
    "heuristic": 1_000_000,
}


@dataclass
class LLMResponse:
    """Normalized JSON response and token usage returned by a provider."""

    data: dict[str, Any]
    raw_text: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    model: str = ""


class ProviderError(RuntimeError):
    """Raised when an LLM provider call fails or returns invalid structured output."""


def extract_json_object(raw_text: str) -> dict[str, Any]:
    """Parse a JSON object from raw model output, stripping code fences and repairing trailing commas."""
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)

    candidates = [cleaned]
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end > start:
        sliced = cleaned[start : end + 1]
        if sliced != cleaned:
            candidates.append(sliced)

    last_err: Exception | None = None
    for cand in candidates:
        for variant in (cand, re.sub(r",\s*([}\]])", r"\1", cand)):
            try:
                parsed = json.loads(variant)
                if isinstance(parsed, dict):
                    return parsed
            except json.JSONDecodeError as exc:
                last_err = exc
    raise ProviderError(f"Model did not return valid JSON: {last_err}")


class LLMProvider(abc.ABC):
    """Abstract interface for structured JSON completions over long contexts."""

    provider_name: str
    model: str

    @abc.abstractmethod
    def complete_json(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.1,
        max_output_tokens: int = 8192,
    ) -> LLMResponse:
        """Execute a structured JSON completion and return parsed output + usage."""


def _http_post_json(
    url: str,
    payload: dict[str, Any],
    headers: dict[str, str],
    timeout_s: int = 180,
    max_retries: int = 4,
) -> dict[str, Any]:
    body = json.dumps(payload).encode("utf-8")
    for attempt in range(max_retries + 1):
        req = urllib.request.Request(url, data=body, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout_s) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:800]
            if exc.code in (429, 500, 502, 503, 504) and attempt < max_retries:
                wait_s = min(20.0, 2.0 * (2**attempt))
                m_retry = re.search(r"retry in\s+(\d+(?:\.\d+)?)s", detail, flags=re.IGNORECASE)
                if m_retry:
                    wait_s = min(65.0, float(m_retry.group(1)) + 1.5)
                time.sleep(wait_s)
                continue
            raise ProviderError(f"HTTP {exc.code} from {url}: {detail}") from exc
        except urllib.error.URLError as exc:
            if attempt < max_retries:
                time.sleep(min(15.0, 2.0 * (2**attempt)))
                continue
            raise ProviderError(f"Network error calling {url}: {exc.reason}") from exc
    raise ProviderError(f"Exhausted retries calling {url}")


class GeminiProvider(LLMProvider):
    """Google Gemini REST adapter (optimized for 1M+ token scientific documents).

    Uses Gemini's official Bearer-auth endpoint (`/v1beta/openai/chat/completions`) so both
    standard AI Studio keys and proxy-swapped Bearer credentials work seamlessly.
    """

    provider_name = "gemini"

    def __init__(
        self,
        model: str | None = None,
        api_key: str | None = None,
        base_url: str | None = None,
    ) -> None:
        self.model = model or DEFAULT_MODELS["gemini"]
        self.api_key = (
            api_key
            or os.environ.get("GOOGLE_API_KEY")
            or os.environ.get("GEMINI_API_KEY")
            or ""
        ).strip()
        if not self.api_key:
            raise ProviderError(
                "Missing Gemini API key. Set GEMINI_API_KEY (or GOOGLE_API_KEY), or use provider='heuristic'."
            )
        self.base_url = (base_url or "https://generativelanguage.googleapis.com/v1beta/openai").rstrip("/")

    def complete_json(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.1,
        max_output_tokens: int = 8192,
    ) -> LLMResponse:
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }
        last_err: Exception | None = None
        for attempt in range(2):
            payload: dict[str, Any] = {
                "model": self.model,
                "temperature": 0.0 if attempt > 0 else temperature,
                "max_tokens": max_output_tokens,
                "response_format": {"type": "json_object"},
                "messages": [
                    {
                        "role": "system",
                        "content": system_prompt
                        + "\n\nRespond ONLY with a single valid, strictly RFC-8259 JSON object.",
                    },
                    {"role": "user", "content": user_prompt},
                ],
            }
            resp = _http_post_json(url, payload, headers)
            choices = resp.get("choices", [])
            if not choices:
                raise ProviderError(f"Gemini returned no choices: {resp}")
            raw_text = choices[0].get("message", {}).get("content", "") or ""
            usage = resp.get("usage", {})
            try:
                parsed = extract_json_object(raw_text)
                return LLMResponse(
                    data=parsed,
                    raw_text=raw_text,
                    prompt_tokens=int(usage.get("prompt_tokens", 0)),
                    completion_tokens=int(usage.get("completion_tokens", 0)),
                    model=self.model,
                )
            except ProviderError as exc:
                last_err = exc
                if attempt == 0:
                    time.sleep(1.0)
                    continue
        raise ProviderError(str(last_err))


class AnthropicProvider(LLMProvider):
    """Anthropic Claude Messages API adapter."""

    provider_name = "anthropic"

    def __init__(
        self,
        model: str | None = None,
        api_key: str | None = None,
        base_url: str | None = None,
    ) -> None:
        self.model = model or DEFAULT_MODELS["anthropic"]
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ProviderError(
                "Missing Anthropic API key. Set ANTHROPIC_API_KEY, or use provider='heuristic'."
            )
        self.base_url = (base_url or "https://api.anthropic.com/v1").rstrip("/")

    def complete_json(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.1,
        max_output_tokens: int = 8192,
    ) -> LLMResponse:
        url = f"{self.base_url}/messages"
        payload: dict[str, Any] = {
            "model": self.model,
            "max_tokens": max_output_tokens,
            "temperature": temperature,
            "system": system_prompt + "\n\nRespond ONLY with a single valid JSON object.",
            "messages": [{"role": "user", "content": user_prompt}],
        }
        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
        }
        resp = _http_post_json(url, payload, headers)
        blocks = resp.get("content", [])
        raw_text = "".join(b.get("text", "") for b in blocks if b.get("type") == "text")
        usage = resp.get("usage", {})
        return LLMResponse(
            data=extract_json_object(raw_text),
            raw_text=raw_text,
            prompt_tokens=int(usage.get("input_tokens", 0)),
            completion_tokens=int(usage.get("output_tokens", 0)),
            model=self.model,
        )


class OpenAICompatibleProvider(LLMProvider):
    """OpenAI Chat Completions adapter (also works with vLLM, Ollama, OpenRouter via base_url)."""

    provider_name = "openai"

    def __init__(
        self,
        model: str | None = None,
        api_key: str | None = None,
        base_url: str | None = None,
    ) -> None:
        self.model = model or DEFAULT_MODELS["openai"]
        self.base_url = (base_url or os.environ.get("OPENAI_BASE_URL") or "https://api.openai.com/v1").rstrip("/")
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        # Allow local OpenAI-compatible servers (e.g. Ollama/vLLM on localhost) without a real key
        if not self.api_key:
            if "localhost" in self.base_url or "127.0.0.1" in self.base_url:
                self.api_key = "local"
            else:
                raise ProviderError(
                    "Missing OpenAI API key. Set OPENAI_API_KEY (or point OPENAI_BASE_URL to localhost), "
                    "or use provider='heuristic'."
                )

    def complete_json(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.1,
        max_output_tokens: int = 8192,
    ) -> LLMResponse:
        url = f"{self.base_url}/chat/completions"
        payload: dict[str, Any] = {
            "model": self.model,
            "temperature": temperature,
            "max_tokens": max_output_tokens,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt + "\n\nRespond ONLY with a single valid JSON object."},
                {"role": "user", "content": user_prompt},
            ],
        }
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }
        resp = _http_post_json(url, payload, headers)
        choices = resp.get("choices", [])
        if not choices:
            raise ProviderError(f"OpenAI-compatible endpoint returned no choices: {resp}")
        raw_text = choices[0].get("message", {}).get("content", "") or ""
        usage = resp.get("usage", {})
        return LLMResponse(
            data=extract_json_object(raw_text),
            raw_text=raw_text,
            prompt_tokens=int(usage.get("prompt_tokens", 0)),
            completion_tokens=int(usage.get("completion_tokens", 0)),
            model=self.model,
        )


def build_provider(
    provider_name: str,
    model: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
) -> LLMProvider:
    """Instantiate the requested LLMProvider."""
    name = provider_name.lower().strip()
    if name == "gemini":
        return GeminiProvider(model=model, api_key=api_key, base_url=base_url)
    if name == "anthropic":
        return AnthropicProvider(model=model, api_key=api_key, base_url=base_url)
    if name == "openai":
        return OpenAICompatibleProvider(model=model, api_key=api_key, base_url=base_url)
    raise ValueError(f"Unsupported LLM provider: {provider_name}")
