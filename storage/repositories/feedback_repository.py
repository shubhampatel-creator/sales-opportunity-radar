
from sqlalchemy import select
from sqlalchemy.orm import Session

from storage.models import Feedback


class FeedbackRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, feedback: Feedback) -> Feedback:
        self.db.add(feedback)
        self.db.flush()
        return feedback

    def get_by_company(self, company_id: str) -> list[Feedback]:
        stmt = select(Feedback).where(
            Feedback.company_id == company_id
        )
        return list(self.db.scalars(stmt).all())
