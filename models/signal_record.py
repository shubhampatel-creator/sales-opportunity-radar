from datetime import date, datetime
from pydantic import BaseModel, Field
from typing import Optional

class SignalRecord(BaseModel):
    signal_id: str

    company_id: Optional[str] = None
    company_name_raw: str

    signal_type: str
    signal_date: date

    evidence_sentence: str
    source_url: str
    source_name: str = "SEC_EDGAR"

    filing_type: str
    confidence: float = Field(ge=0, le=1)

    collected_at: datetime
    run_id: str
