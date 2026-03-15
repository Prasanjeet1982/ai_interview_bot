import json
from typing import Any, Dict

from backend.llm.ollama_client import OllamaLLM
from backend.llm.prompt_templates import coding_question_prompt, coding_evaluation_prompt


class CodingInterviewerAgent:
    """Agent responsible for coding questions and evaluation."""

    def __init__(self, llm: OllamaLLM | None = None) -> None:
        self.llm = llm or OllamaLLM()

    async def generate_problem(self, role: str, level: str = "mid") -> str:
        prompt = coding_question_prompt(role, level)
        return (await self.llm.generate(prompt)).strip()

    async def evaluate_solution(self, problem: str, code: str) -> Dict[str, Any]:
        prompt = coding_evaluation_prompt(problem, code)
        raw = await self.llm.generate(prompt, json_output=True)
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            start = raw.find("{")
            end = raw.rfind("}")
            if start != -1 and end != -1:
                return json.loads(raw[start : end + 1])
            raise

