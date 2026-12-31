
import uuid

from models.raw_document import RawDocument
from matching.normalizer import normalize_company_name
from storage.models import Company
from storage.repositories import CompanyRepository


class CompanyMatcher:
    def __init__(self, company_repository: CompanyRepository):
        self.company_repository = company_repository

    def match(self, document: RawDocument) -> str:
        cik = self._normalize_cik(document.sec_cik)

        if not document.company_name.strip():
            raise ValueError("Company name cannot be empty.")

        # 1. Look up company by SEC CIK
        existing_company = self.company_repository.get_by_cik(cik)

        if existing_company:
            return existing_company.company_id

        # 2. Create a new company record
        company_name = normalize_company_name(document.company_name)

        if not company_name:
            raise ValueError("Normalized company name cannot be empty.")

        company = Company(
            company_id=str(uuid.uuid4()),
            company_name=company_name,
            sec_cik=cik
        )

        self.company_repository.create(company)

        return company.company_id

    @staticmethod
    def _normalize_cik(cik: str) -> str:
        cik = str(cik).strip()

        if not cik.isdigit():
            raise ValueError(f"Invalid SEC CIK: {cik}")

        return cik.zfill(10)
