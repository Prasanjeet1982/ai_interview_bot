import json
from typing import Any, Dict

from backend.llm.ollama_client import OllamaLLM
from backend.llm.prompt_templates import evaluation_prompt


class EvaluationAgent:
    """Agent that scores interviews and produces evaluation JSON."""

    def __init__(self, llm: OllamaLLM | None = None) -> None:
        self.llm = llm or OllamaLLM()

    async def evaluate(self, transcript: str, role: str) -> Dict[str, Any]:
        prompt = evaluation_prompt(transcript, role)
        raw = await self.llm.generate(prompt, json_output=True)
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            start = raw.find("{")
            end = raw.rfind("}")
            if start != -1 and end != -1:
                return json.loads(raw[start : end + 1])
            raise

