from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.agents.coding_interviewer_agent import CodingInterviewerAgent
from backend.agents.evaluation_agent import EvaluationAgent
from backend.agents.resume_screening_agent import ResumeScreeningAgent
from backend.app.database import get_db
from backend.interview_engine.interview_manager import InterviewManager
from backend.models.candidate_models import Candidate
from backend.storage.candidate_repository import CandidateRepository
from backend.storage.interview_repository import InterviewRepository
from backend.llm.ollama_client import OllamaError


router = APIRouter(prefix="/interview", tags=["interview"])

interview_manager = InterviewManager()
coding_agent = CodingInterviewerAgent()
evaluation_agent = EvaluationAgent()
resume_agent = ResumeScreeningAgent()


class StartInterviewRequest(BaseModel):
    candidate_id: int


class StartInterviewResponse(BaseModel):
    interview_id: int
    first_question: str


class AnswerRequest(BaseModel):
    interview_id: int
    answer: str


class AnswerResponse(BaseModel):
    next_question: Optional[str] = None
    finished: bool = False


class EndInterviewRequest(BaseModel):
    interview_id: int


class EndInterviewResponse(BaseModel):
    interview_id: int
    evaluation: dict


@router.post("/start", response_model=StartInterviewResponse)
async def start_interview(
    payload: StartInterviewRequest, db: Session = Depends(get_db)
) -> StartInterviewResponse:
    c_repo = CandidateRepository(db)
    i_repo = InterviewRepository(db)

    candidate = c_repo.get_candidate(payload.candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    interview = i_repo.create_interview(candidate.id)

    session = interview_manager.start_session(
        interview.id,
        candidate.id,
        candidate.role,
        candidate.skills or "",
        years=3,  # could be improved by resume parsing
    )

    try:
        first_question = await interview_manager.next_question(interview.id)
    except OllamaError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Ollama error: {exc}",
        ) from exc

    # persist transcript
    i_repo.update_interview_transcript(interview.id, session.memory.to_text())

    return StartInterviewResponse(interview_id=interview.id, first_question=first_question)


@router.post("/answer", response_model=AnswerResponse)
async def submit_answer(
    payload: AnswerRequest, db: Session = Depends(get_db)
) -> AnswerResponse:
    i_repo = InterviewRepository(db)
    interview = i_repo.get_interview(payload.interview_id)
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")

    session = interview_manager.get_session(interview.id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Interview session not active",
        )

    interview_manager.record_answer(interview.id, payload.answer)

    if interview_manager.is_finished(interview.id):
        # persist transcript
        i_repo.update_interview_transcript(interview.id, session.memory.to_text())
        return AnswerResponse(next_question=None, finished=True)

    try:
        question = await interview_manager.next_question(interview.id)
    except OllamaError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Ollama error: {exc}",
        ) from exc

    # persist transcript
    i_repo.update_interview_transcript(interview.id, session.memory.to_text())
    return AnswerResponse(next_question=question, finished=False)


@router.post("/end", response_model=EndInterviewResponse)
async def end_interview(
    payload: EndInterviewRequest, db: Session = Depends(get_db)
) -> EndInterviewResponse:
    i_repo = InterviewRepository(db)
    c_repo = CandidateRepository(db)

    interview = i_repo.get_interview(payload.interview_id)
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")

    candidate: Candidate | None = c_repo.get_candidate(interview.candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    session = interview_manager.get_session(interview.id)
    if not session:
        # Reconstruct minimal transcript if needed
        transcript = interview.transcript or ""
    else:
        transcript = session.memory.to_text()

    try:
        evaluation = await evaluation_agent.evaluate(transcript, candidate.role)
    except OllamaError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Ollama error: {exc}",
        ) from exc

    overall_score = float(evaluation.get("overall_score") or 0)
    import json

    i_repo.set_interview_evaluation(
        interview.id, interview_score=overall_score, evaluation_json=json.dumps(evaluation)
    )

    return EndInterviewResponse(interview_id=interview.id, evaluation=evaluation)

