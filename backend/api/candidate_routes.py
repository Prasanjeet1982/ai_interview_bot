from pathlib import Path
from typing import List, Optional

import pdfplumber
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi import BackgroundTasks
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.agents.resume_screening_agent import ResumeScreeningAgent
from backend.agents.ranking_agent import RankingAgent
from backend.app.database import get_db
from backend.models.candidate_models import Candidate
from backend.storage.candidate_repository import CandidateRepository
from backend.storage.interview_repository import InterviewRepository
from backend.llm.ollama_client import OllamaError


DATA_DIR = Path("data")
RESUME_DIR = DATA_DIR / "resumes"
TRANSCRIPT_DIR = DATA_DIR / "transcripts"

RESUME_DIR.mkdir(parents=True, exist_ok=True)
TRANSCRIPT_DIR.mkdir(parents=True, exist_ok=True)

router = APIRouter(prefix="/candidate", tags=["candidate"])


class CandidateCreateRequest(BaseModel):
    name: str
    email: str
    role: str
    skills: Optional[str] = None


class CandidateResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str
    skills: Optional[str] = None
    resume_path: Optional[str] = None
    resume_score: Optional[float] = None

    class Config:
        orm_mode = True


class CandidateReport(BaseModel):
    candidate: CandidateResponse
    latest_interview: Optional[dict] = None
    coding_tests: List[dict] = []


@router.post("/", response_model=CandidateResponse)
def create_candidate(
    payload: CandidateCreateRequest, db: Session = Depends(get_db)
) -> Candidate:
    repo = CandidateRepository(db)
    return repo.create_candidate(
        name=payload.name,
        email=payload.email,
        role=payload.role,
        skills=payload.skills,
    )


@router.get("/", response_model=List[CandidateResponse])
def list_candidates(db: Session = Depends(get_db)) -> List[Candidate]:
    repo = CandidateRepository(db)
    return repo.list_candidates()


async def _process_resume_and_update(
    candidate_id: int, role: str, resume_text: str, db: Session
) -> None:
    agent = ResumeScreeningAgent()
    try:
        result = await agent.analyze_resume(resume_text, role)
    except OllamaError as exc:
        # Log and skip scoring; keep candidate without resume_score
        print(f"Ollama error during resume analysis: {exc}")
        return

    repo = CandidateRepository(db)
    cand = repo.get_candidate(candidate_id)
    if not cand:
        return
    cand.resume_score = float(result.get("fit_score") or 0)
    # naive merge of skills
    skills = result.get("skills") or []
    if skills:
        cand.skills = ", ".join(skills)
    db.add(cand)
    db.commit()


@router.post("/resume/upload/{candidate_id}", response_model=CandidateResponse)
async def upload_resume(
    candidate_id: int,
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db),
) -> Candidate:
    repo = CandidateRepository(db)
    candidate = repo.get_candidate(candidate_id)
    if not candidate:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Candidate not found")

    suffix = Path(file.filename).suffix or ".pdf"
    dest_path = RESUME_DIR / f"candidate_{candidate_id}{suffix}"

    content = await file.read()
    dest_path.write_bytes(content)

    resume_text = ""
    if suffix.lower() == ".pdf":
        try:
            with pdfplumber.open(dest_path) as pdf:
                for page in pdf.pages:
                    resume_text += page.extract_text() or ""
        except Exception as exc:  # noqa: BLE001
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to parse PDF: {exc}",
            ) from exc
    else:
        resume_text = dest_path.read_text(encoding="utf-8", errors="ignore")

    candidate.resume_path = str(dest_path)
    db.add(candidate)
    db.commit()
    db.refresh(candidate)

    background_tasks.add_task(
        _process_resume_and_update, candidate_id, candidate.role, resume_text, db
    )

    return candidate


@router.get("/report/{candidate_id}", response_model=CandidateReport)
def get_candidate_report(
    candidate_id: int, db: Session = Depends(get_db)
) -> CandidateReport:
    c_repo = CandidateRepository(db)
    i_repo = InterviewRepository(db)

    candidate = c_repo.get_candidate(candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    interviews = i_repo.list_interviews_for_candidate(candidate_id)
    latest = interviews[0] if interviews else None

    latest_dict = None
    if latest:
        latest_dict = {
            "id": latest.id,
            "date": latest.date.isoformat(),
            "transcript": latest.transcript,
            "interview_score": latest.interview_score,
            "evaluation_json": latest.evaluation_json,
        }

    # coding tests summary (simple)
    coding_tests = []
    for ct in db.execute("SELECT * FROM coding_tests WHERE candidate_id = :cid", {"cid": candidate_id}):
        row = dict(ct)
        coding_tests.append(row)

    return CandidateReport(
        candidate=candidate,
        latest_interview=latest_dict,
        coding_tests=coding_tests,
    )


@router.get("/ranking")
def get_ranking(db: Session = Depends(get_db)):
    c_repo = CandidateRepository(db)
    i_repo = InterviewRepository(db)
    ranking_agent = RankingAgent()

    candidates = c_repo.list_candidates()
    enriched = []
    for c in candidates:
        interviews = i_repo.list_interviews_for_candidate(c.id)
        interview_score = interviews[0].interview_score if interviews else 0
        # very naive coding score: parse average from evaluation JSON if exists
        coding_score = 0.0
        row = db.execute(
            "SELECT evaluation FROM coding_tests WHERE candidate_id = :cid ORDER BY id DESC LIMIT 1",
            {"cid": c.id},
        ).first()
        if row and row[0]:
            try:
                import json

                ev = json.loads(row[0])
                coding_score = float(ev.get("correctness_score") or 0)
            except Exception:  # noqa: BLE001
                coding_score = 0.0

        enriched.append(
            {
                "id": c.id,
                "name": c.name,
                "role": c.role,
                "resume_score": c.resume_score or 0,
                "interview_score": interview_score or 0,
                "coding_score": coding_score,
            }
        )

    ranked = ranking_agent.rank_candidates(enriched)
    return ranked

