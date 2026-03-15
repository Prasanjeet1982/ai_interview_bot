import json
from typing import Any, Dict

from backend.llm.ollama_client import OllamaLLM
from backend.llm.prompt_templates import resume_analysis_prompt


class ResumeScreeningAgent:
    """Agent that analyzes resumes and outputs structured JSON."""

    def __init__(self, llm: OllamaLLM | None = None) -> None:
        self.llm = llm or OllamaLLM()

    async def analyze_resume(self, resume_text: str, role: str) -> Dict[str, Any]:
        prompt = resume_analysis_prompt(resume_text, role)
        raw = await self.llm.generate(prompt, json_output=True)
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            # Fallback: try to fix common issues by wrapping in {}
            try:
                start = raw.find("{")
                end = raw.rfind("}")
                if start != -1 and end != -1:
                    data = json.loads(raw[start : end + 1])
                else:
                    raise
            except Exception as exc:  # noqa: BLE001
                raise ValueError(f"Failed to parse resume analysis JSON: {raw}") from exc
        return data

