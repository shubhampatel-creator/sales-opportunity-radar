
from sqlalchemy import select
from sqlalchemy.orm import Session

from storage.models import Score


class ScoreRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, score: Score) -> Score:
        self.db.add(score)
        self.db.flush()
        return score

    def get_latest_by_company(self, company_id: str) -> Score | None:
        stmt = (
            select(Score)
            .where(Score.company_id == company_id)
            .order_by(Score.calculated_at.desc())
            .limit(1)
        )
        return self.db.scalar(stmt)

    def get_by_company(self, company_id: str) -> list[Score]:
        stmt = select(Score).where(
            Score.company_id == company_id
        )
        return list(self.db.scalars(stmt).all())
