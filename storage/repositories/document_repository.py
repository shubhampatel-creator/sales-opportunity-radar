
from sqlalchemy import select
from sqlalchemy.orm import Session

from storage.models import Document


class DocumentRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, document_id: str) -> Document | None:
        return self.db.get(Document, document_id)

    def get_by_accession(self, accession_number: str) -> Document | None:
        stmt = select(Document).where(
            Document.accession_number == accession_number
        )
        return self.db.scalar(stmt)

    def create(self, document: Document) -> Document:
        self.db.add(document)
        self.db.flush()
        return document

    def get_by_company(self, company_id: str) -> list[Document]:
        stmt = select(Document).where(
            Document.company_id == company_id
        )
        return list(self.db.scalars(stmt).all())
