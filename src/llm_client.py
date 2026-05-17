"""
OpenRouter API client for content generation.
"""

import asyncio
import logging
import os
import random
import time
from typing import Optional

import httpx
import tiktoken

logger = logging.getLogger(__name__)

OPENROUTER_BASE = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "deepseek/deepseek-v4-pro"
OPENROUTER_FALLBACK_MODELS = [
    "deepseek/deepseek-v4-pro",
    "inclusionai/ring-2.6-1t",
    "google/gemma-4-31b-it:free",
    "google/gemma-4-26b-a4b-it",
    "google/gemma-4-26b-a4b-it:free",
    "liquid/lfm-2-24b-a2b",
    "qwen/qwen3.5-9b",
    "qwen/qwen3.5-flash-02-23",
]
GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
DEFAULT_GEMINI_MODEL = "gemini-3-flash-preview"
GEMINI_FALLBACK_MODELS = [
    "gemini-3-flash-preview",
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-2.0-flash-001",
    "gemini-1.5-flash-latest",
    "gemini-1.5-flash",
]


class LLMClient:
    """Async OpenRouter client with retry and token budgeting."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        max_context: int = 131_072,
        max_retries: int = 6,
        referer: str = "https://ai-seo-fte.local",
        title: str = "AI SEO Content Agent",
    ):
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY", "")
        self.model = model or os.getenv("OPENROUTER_MODEL", DEFAULT_MODEL)
        model_order = os.getenv("OPENROUTER_MODEL_FALLBACK_ORDER", "").strip()
        if model_order:
            requested = [m.strip() for m in model_order.split(",") if m.strip()]
            base_candidates = [self.model] + requested + OPENROUTER_FALLBACK_MODELS
        else:
            base_candidates = [self.model] + OPENROUTER_FALLBACK_MODELS
        self.openrouter_model_candidates = list(dict.fromkeys(base_candidates))
        self.max_context = max_context
        self.max_retries = max_retries
        self.referer = referer
        self.title = title
        self._encoding = None
        self.min_interval_sec = float(os.getenv("OPENROUTER_MIN_INTERVAL_SEC", "0"))
        self._last_request_ts = 0.0
        self.gemini_api_key = os.getenv("GEMINI_API_KEY", "")
        self.gemini_model = os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL)
        candidate_models = [self.gemini_model] + [m for m in GEMINI_FALLBACK_MODELS if m != self.gemini_model]
        self.gemini_model_candidates = list(dict.fromkeys(candidate_models))
        self.gemini_min_interval_sec = float(os.getenv("GEMINI_MIN_INTERVAL_SEC", "0"))
        self._last_gemini_request_ts = 0.0
        # Enforce OpenRouter-only mode for cost/control stability.
        order = os.getenv("LLM_PROVIDER_ORDER", "openrouter")
        requested = [p.strip().lower() for p in order.split(",") if p.strip()]
        self.provider_order = ["openrouter"] if "openrouter" in requested or not requested else ["openrouter"]

    def _get_encoding(self):
        if self._encoding is None:
            try:
                self._encoding = tiktoken.get_encoding("cl100k_base")
            except Exception:
                self._encoding = None
        return self._encoding

    def count_tokens(self, text: str) -> int:
        enc = self._get_encoding()
        if enc:
            return len(enc.encode(text))
        return len(text) // 4

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": self.referer,
            "X-Title": self.title,
        }

    @staticmethod
    def _parse_gemini_retry_after(response) -> Optional[float]:
        """Pick Retry-After header or RetryInfo.retryDelay from Google error body."""
        header = response.headers.get("Retry-After")
        if header:
            try:
                return float(header)
            except (TypeError, ValueError):
                pass
        try:
            body = response.json()
        except Exception:
            return None
        details = body.get("error", {}).get("details", []) or []
        for d in details:
            if "RetryInfo" in d.get("@type", ""):
                delay = d.get("retryDelay", "")
                if isinstance(delay, str) and delay.endswith("s"):
                    try:
                        return float(delay[:-1])
                    except ValueError:
                        return None
        return None

    async def _pace(self, provider: str, min_interval: float, last_ts: float) -> None:
        if min_interval <= 0:
            return
        elapsed = time.time() - last_ts
        if elapsed < min_interval:
            wait_gap = min_interval - elapsed
            logger.info("Pacing %s request by %.2fs", provider, wait_gap)
            await asyncio.sleep(wait_gap)

    async def _generate_openrouter(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 8000,
    ) -> str:
        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY is not set")

        last_error = None
        for model_name in self.openrouter_model_candidates:
            try:
                content = await self._call_openrouter_model(
                    model_name=model_name,
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                if model_name != self.model:
                    logger.info("OpenRouter fallback model worked: %s — promoting", model_name)
                    self.model = model_name
                return content
            except Exception as e:
                last_error = e
                logger.warning("OpenRouter model %s failed, trying next: %s", model_name, e)
                continue

        raise RuntimeError(f"All OpenRouter models failed: {last_error}")

    async def _call_openrouter_model(
        self,
        model_name: str,
        system_prompt: str,
        user_prompt: str,
        temperature: float,
        max_tokens: int,
    ) -> str:
        payload = {
            "model": model_name,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        last_error = None
        retries = max(2, min(self.max_retries, 3))
        for attempt in range(retries):
            try:
                await self._pace("OpenRouter", self.min_interval_sec, self._last_request_ts)
                async with httpx.AsyncClient(timeout=120.0) as client:
                    response = await client.post(
                        OPENROUTER_BASE,
                        headers=self._headers(),
                        json=payload,
                    )
                self._last_request_ts = time.time()

                if response.status_code == 429:
                    retry_after = response.headers.get("Retry-After")
                    if retry_after and retry_after.isdigit():
                        wait = int(retry_after)
                    else:
                        wait = min(30, (2 ** attempt) + random.uniform(0.2, 1.2))
                    logger.warning("OpenRouter rate limited (429), retrying in %ss", wait)
                    await asyncio.sleep(wait)
                    continue

                if response.status_code in (502, 503, 504):
                    wait = min(20, (2 ** attempt) + random.uniform(0.2, 1.0))
                    logger.warning("OpenRouter server error %s, retrying in %ss", response.status_code, wait)
                    await asyncio.sleep(wait)
                    continue

                response.raise_for_status()
                data = response.json()
                choices = data.get("choices", [])
                if not choices:
                    raise ValueError("No choices in OpenRouter response")
                content = choices[0].get("message", {}).get("content", "")
                if not content:
                    raise ValueError("Empty content in OpenRouter response")
                return content.strip()

            except httpx.HTTPStatusError as e:
                last_error = e
                if e.response.status_code not in (429, 502, 503, 504):
                    raise
                wait = min(30, (2 ** attempt) + random.uniform(0.2, 1.2))
                await asyncio.sleep(wait)
            except Exception as e:
                last_error = e
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(min(20, (2 ** attempt) + random.uniform(0.2, 1.0)))
                else:
                    raise

        raise RuntimeError(f"OpenRouter request failed for model {model_name} after {retries} retries: {last_error}")

    async def _generate_gemini(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 8000,
    ) -> str:
        if not self.gemini_api_key:
            raise ValueError("GEMINI_API_KEY is not set")

        last_error = None
        for model_name in self.gemini_model_candidates:
            try:
                content = await self._call_gemini_model(
                    model_name, system_prompt, user_prompt, temperature, max_tokens
                )
                if model_name != self.gemini_model:
                    logger.info("Gemini fallback model worked: %s — promoting", model_name)
                    self.gemini_model = model_name
                return content
            except httpx.HTTPStatusError as e:
                last_error = e
                if e.response.status_code == 404:
                    logger.warning("Gemini model %s not found, trying next candidate", model_name)
                    continue
                raise
            except RuntimeError as e:
                # Hard quota exhaustion is account-wide, no point trying other models.
                if "gemini_quota_exhausted" in str(e):
                    raise
                last_error = e
                logger.warning("Gemini model %s failed: %s", model_name, e)
                continue
            except Exception as e:
                last_error = e
                logger.warning("Gemini model %s failed: %s", model_name, e)
                continue

        raise RuntimeError(f"All Gemini models failed: {last_error}")

    async def _call_gemini_model(
        self,
        model_name: str,
        system_prompt: str,
        user_prompt: str,
        temperature: float,
        max_tokens: int,
    ) -> str:
        endpoint = f"{GEMINI_BASE}/{model_name}:generateContent"
        generation_config: dict = {
            "temperature": temperature,
            "maxOutputTokens": min(max_tokens, 8192),
        }
        # Gemini 2.5 / 3.x models reserve tokens for internal "thinking" by default,
        # which can leave no budget for actual output. Disable it for safety.
        if any(tag in model_name for tag in ("2.5", "3-", "3.")):
            generation_config["thinkingConfig"] = {"thinkingBudget": 0}
        payload = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [
                {"role": "user", "parts": [{"text": user_prompt}]}
            ],
            "generationConfig": generation_config,
        }
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": self.gemini_api_key,
        }

        last_error = None
        retries = max(2, min(self.max_retries, 3))
        for attempt in range(retries):
            try:
                await self._pace("Gemini", self.gemini_min_interval_sec, self._last_gemini_request_ts)
                async with httpx.AsyncClient(timeout=120.0) as client:
                    response = await client.post(endpoint, headers=headers, json=payload)
                self._last_gemini_request_ts = time.time()

                if response.status_code == 429:
                    retry_after = self._parse_gemini_retry_after(response)
                    if retry_after is None or retry_after > 45:
                        logger.warning(
                            "Gemini quota exhausted (429): %s",
                            response.text[:300].replace("\n", " "),
                        )
                        raise RuntimeError("gemini_quota_exhausted")
                    wait = retry_after
                    logger.warning("Gemini rate limited (429), retrying in %.1fs", wait)
                    await asyncio.sleep(wait)
                    continue

                if response.status_code in (500, 502, 503, 504):
                    wait = min(20, (2 ** attempt) + random.uniform(0.2, 1.0))
                    logger.warning("Gemini server error %s, retrying in %ss", response.status_code, wait)
                    await asyncio.sleep(wait)
                    continue

                response.raise_for_status()
                data = response.json()
                candidates = data.get("candidates", [])
                if not candidates:
                    block = data.get("promptFeedback", {}).get("blockReason")
                    raise ValueError(f"No candidates in Gemini response (block={block})")
                cand0 = candidates[0]
                finish_reason = cand0.get("finishReason")
                parts = cand0.get("content", {}).get("parts", [])
                text_chunks = [p.get("text", "") for p in parts if isinstance(p, dict)]
                content = "\n".join([t for t in text_chunks if t]).strip()
                if not content:
                    raise ValueError(
                        f"Empty content in Gemini response (finishReason={finish_reason})"
                    )
                return content

            except httpx.HTTPStatusError as e:
                last_error = e
                if e.response.status_code not in (429, 500, 502, 503, 504):
                    raise
                wait = min(30, (2 ** attempt) + random.uniform(0.2, 1.2))
                await asyncio.sleep(wait)
            except Exception as e:
                last_error = e
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(min(20, (2 ** attempt) + random.uniform(0.2, 1.0)))
                else:
                    raise

        raise RuntimeError(f"Gemini request failed after {self.max_retries} retries: {last_error}")

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 8000,
    ) -> str:
        """Generate content with provider fallback (Gemini/OpenRouter)."""

        total_input = self.count_tokens(system_prompt) + self.count_tokens(user_prompt)
        if total_input > self.max_context - max_tokens:
            logger.warning(
                "Prompt may exceed context window: %s tokens (max %s)",
                total_input,
                self.max_context,
            )

        last_error = None
        for provider in self.provider_order:
            try:
                if provider == "gemini":
                    logger.info("LLM provider: Gemini")
                    return await self._generate_gemini(
                        system_prompt, user_prompt, temperature, max_tokens
                    )
                if provider == "openrouter":
                    logger.info("LLM provider: OpenRouter")
                    return await self._generate_openrouter(
                        system_prompt, user_prompt, temperature, max_tokens
                    )
            except Exception as e:
                last_error = e
                logger.warning("Provider %s failed, trying next: %s", provider, e)
                continue

        raise RuntimeError(
            f"All configured LLM providers failed ({','.join(self.provider_order)}): {last_error}"
        )

    def generate_sync(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 8000,
    ) -> str:
        """Synchronous wrapper for generate."""
        return asyncio.run(
            self.generate(system_prompt, user_prompt, temperature, max_tokens)
        )
