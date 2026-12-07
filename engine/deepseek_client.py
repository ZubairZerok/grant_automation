import os
import json
import time
import logging
from openai import OpenAI

logger = logging.getLogger(__name__)

class DeepSeekClient:
    """Wraps DeepSeek API with retry logic using the official openai package."""

    def __init__(self, api_key=None):
        from dotenv import load_dotenv
        load_dotenv()
        
        self.api_key = api_key or os.environ.get("DEEPSEEK_API_KEY")
        if not self.api_key:
            raise ValueError("DEEPSEEK_API_KEY is not set.")
            
        self.client = OpenAI(
            api_key=self.api_key,
            base_url="https://api.deepseek.com"
        )
        # Using deepseek-chat instead of reasoner for reliable JSON extraction
        self.model = "deepseek-chat"

    def analyze(self, system_prompt: str, user_prompt: str) -> str:
        max_retries = 12
        delay = 5.0

        for attempt in range(1, max_retries + 2):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    response_format={"type": "json_object"},
                    max_tokens=2048,
                    temperature=0.1
                )
                
                usage = response.usage
                if usage:
                    cache_hit = getattr(usage, 'prompt_cache_hit_tokens', 0)
                    cache_miss = getattr(usage, 'prompt_cache_miss_tokens', 0)
                    if cache_hit > 0:
                        logger.info(f"DeepSeek Cache Hit: {cache_hit} tokens (Miss: {cache_miss})")

                return response.choices[0].message.content
                
            except Exception as exc:
                if "429" in str(exc) or "RateLimitError" in str(type(exc)):
                    logger.warning("Rate limit 429 hit. Attempt %d/%d. Waiting %.0f s...", attempt, max_retries, delay)
                    time.sleep(delay)
                    delay = min(delay * 2, 60.0)
                    continue
                
                if attempt > max_retries:
                    logger.error("All %d retries exhausted. Last error: %s", max_retries, exc)
                    raise RuntimeError(f"API failed after {max_retries} retries: {exc}") from exc

                logger.warning(
                    "Attempt %d/%d failed (%s). Retrying in %.0f s...",
                    attempt, max_retries, exc, delay
                )
                time.sleep(delay)
                delay = min(delay * 2, 60.0)
