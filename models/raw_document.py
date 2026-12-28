from datetime import date, datetime
from pydantic import BaseModel


class RawDocument(BaseModel):
    document_id: str
    company_name: str
    sec_cik: str
    accession_number: str
    filing_type: str
    published_date: date
    source_url: str
    document_text: str
    source_name: str = "SEC_EDGAR"
    collected_at: datetime
