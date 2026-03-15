from typing import Any, Dict, Optional

import httpx

from backend.app.config import settings


class OllamaError(RuntimeError):
    pass


class OllamaLLM:
    """Simple Ollama HTTP client wrapper."""

    def __init__(
        self,
        base_url: str | None = None,
        default_model: str | None = None,
        timeout: int | None = None,
    ) -> None:
        self.base_url = base_url or settings.ollama_base_url
        self.default_model = default_model or settings.ollama_default_model
        self.timeout = timeout or settings.ollama_timeout_seconds

    async def generate(
        self,
        prompt: str,
        model: Optional[str] = None,
        temperature: float = 0.2,
        json_output: bool = False,
    ) -> str:
        url = f"{self.base_url}/api/generate"
        payload: Dict[str, Any] = {
            "model": model or self.default_model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": temperature},
        }
        if json_output:
            payload["format"] = "json"

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                resp = await client.post(url, json=payload)
        except httpx.RequestError as exc:
            raise OllamaError(
                f"Error connecting to Ollama at {self.base_url}: {exc}"
            ) from exc

        if resp.status_code != 200:
            raise OllamaError(
                f"Ollama returned status {resp.status_code}: {resp.text}"
            )

        data = resp.json()
        return data.get("response", "")

