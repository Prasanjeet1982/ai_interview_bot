from typing import List, Optional

from sqlalchemy.orm import Session

from backend.models.interview_models import Interview, CodingTest


class InterviewRepository:
    """Data access layer for interviews and coding tests."""

    def __init__(self, db: Session):
        self.db = db

    def create_interview(self, candidate_id: int) -> Interview:
        interview = Interview(candidate_id=candidate_id, transcript="")
        self.db.add(interview)
        self.db.commit()
        self.db.refresh(interview)
        return interview

    def update_interview_transcript(
        self, interview_id: int, transcript: str
    ) -> Optional[Interview]:
        interview = self.db.query(Interview).filter(Interview.id == interview_id).first()
        if not interview:
            return None
        interview.transcript = transcript
        self.db.commit()
        self.db.refresh(interview)
        return interview

    def set_interview_evaluation(
        self, interview_id: int, interview_score: float, evaluation_json: str
    ) -> Optional[Interview]:
        interview = self.db.query(Interview).filter(Interview.id == interview_id).first()
        if not interview:
            return None
        interview.interview_score = interview_score
        interview.evaluation_json = evaluation_json
        self.db.commit()
        self.db.refresh(interview)
        return interview

    def get_interview(self, interview_id: int) -> Optional[Interview]:
        return self.db.query(Interview).filter(Interview.id == interview_id).first()

    def list_interviews_for_candidate(self, candidate_id: int) -> List[Interview]:
        return (
            self.db.query(Interview)
            .filter(Interview.candidate_id == candidate_id)
            .order_by(Interview.date.desc())
            .all()
        )

    def create_coding_test(self, candidate_id: int, problem: str) -> CodingTest:
        ct = CodingTest(candidate_id=candidate_id, problem=problem)
        self.db.add(ct)
        self.db.commit()
        self.db.refresh(ct)
        return ct

    def set_coding_evaluation(
        self, coding_test_id: int, submitted_code: str, evaluation: str
    ) -> Optional[CodingTest]:
        ct = self.db.query(CodingTest).filter(CodingTest.id == coding_test_id).first()
        if not ct:
            return None
        ct.submitted_code = submitted_code
        ct.evaluation = evaluation
        self.db.commit()
        self.db.refresh(ct)
        return ct

