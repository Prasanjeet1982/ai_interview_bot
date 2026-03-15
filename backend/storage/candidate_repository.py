from typing import List, Optional

from sqlalchemy.orm import Session

from backend.models.candidate_models import Candidate


class CandidateRepository:
    """Data access layer for candidates."""

    def __init__(self, db: Session):
        self.db = db

    def create_candidate(
        self,
        name: str,
        email: str,
        role: str,
        skills: str | None = None,
        resume_path: str | None = None,
        resume_score: float | None = None,
    ) -> Candidate:
        candidate = Candidate(
            name=name,
            email=email,
            role=role,
            skills=skills,
            resume_path=resume_path,
            resume_score=resume_score,
        )
        self.db.add(candidate)
        self.db.commit()
        self.db.refresh(candidate)
        return candidate

    def get_candidate(self, candidate_id: int) -> Optional[Candidate]:
        return self.db.query(Candidate).filter(Candidate.id == candidate_id).first()

    def list_candidates(self) -> List[Candidate]:
        return self.db.query(Candidate).all()

