
from sqlalchemy import select
from sqlalchemy.orm import Session

from storage.models import Company


class CompanyRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_cik(self, sec_cik: str) -> Company | None:
        stmt = select(Company).where(Company.sec_cik == sec_cik)
        return self.db.scalar(stmt)

    def get_by_id(self, company_id: str) -> Company | None:
        return self.db.get(Company, company_id)

    def create(self, company: Company) -> Company:
        self.db.add(company)
        self.db.flush()
        return company

    def get_all(self) -> list[Company]:
        stmt = select(Company)
        return list(self.db.scalars(stmt).all())
