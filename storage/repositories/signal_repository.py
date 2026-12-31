
from sqlalchemy import select
from sqlalchemy.orm import Session

from storage.models import Signal


class SignalRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, signal_id: str) -> Signal | None:
        return self.db.get(Signal, signal_id)

    def create(self, signal: Signal) -> Signal:
        self.db.add(signal)
        self.db.flush()
        return signal

    def get_by_company(self, company_id: str) -> list[Signal]:
        stmt = select(Signal).where(
            Signal.company_id == company_id
        )
        return list(self.db.scalars(stmt).all())

    def get_by_document(self, document_id: str) -> list[Signal]:
        stmt = select(Signal).where(
            Signal.document_id == document_id
        )
        return list(self.db.scalars(stmt).all())
