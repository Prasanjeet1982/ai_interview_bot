from backend.interview_engine.conversation_memory import ConversationMemory
from backend.llm.ollama_client import OllamaLLM
from backend.llm.prompt_templates import interview_question_prompt


class InterviewerAgent:
    """General interviewer that asks dynamic questions."""

    def __init__(self, llm: OllamaLLM | None = None) -> None:
        self.llm = llm or OllamaLLM()

    async def next_question(
        self,
        memory: ConversationMemory,
        role: str,
        skills: str,
        years_experience: int,
    ) -> str:
        history = memory.to_text()
        prompt = interview_question_prompt(role, skills, years_experience, history)
        question = await self.llm.generate(prompt)
        return question.strip()

