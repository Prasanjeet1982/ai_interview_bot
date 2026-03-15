from typing import Dict

from backend.agents.interviewer_agent import InterviewerAgent
from backend.agents.evaluation_agent import EvaluationAgent
from backend.interview_engine.conversation_memory import ConversationMemory


class InterviewSession:
    def __init__(self, candidate_id: int, role: str, skills: str, years_experience: int):
        self.candidate_id = candidate_id
        self.role = role
        self.skills = skills
        self.years_experience = years_experience
        self.memory = ConversationMemory()
        self.questions_asked = 0
        self.max_questions = 8


class InterviewManager:
    """In-memory manager mapping interview IDs to conversation state."""

    def __init__(self) -> None:
        self.sessions: Dict[int, InterviewSession] = {}
        self.interviewer = InterviewerAgent()
        self.evaluator = EvaluationAgent()

    def start_session(
        self, interview_id: int, candidate_id: int, role: str, skills: str, years: int
    ) -> InterviewSession:
        session = InterviewSession(candidate_id, role, skills, years)
        self.sessions[interview_id] = session
        return session

    def get_session(self, interview_id: int) -> InterviewSession | None:
        return self.sessions.get(interview_id)

    async def next_question(self, interview_id: int) -> str:
        session = self.sessions[interview_id]
        question = await self.interviewer.next_question(
            session.memory, session.role, session.skills, session.years_experience
        )
        session.memory.add_turn("AI", question)
        session.questions_asked += 1
        return question

    def record_answer(self, interview_id: int, answer: str) -> None:
        session = self.sessions[interview_id]
        session.memory.add_turn("Candidate", answer)

    def is_finished(self, interview_id: int) -> bool:
        session = self.sessions[interview_id]
        return session.questions_asked >= session.max_questions

    async def evaluate(self, interview_id: int) -> dict:
        session = self.sessions[interview_id]
        transcript = session.memory.to_text()
        return await self.evaluator.evaluate(transcript, session.role)

