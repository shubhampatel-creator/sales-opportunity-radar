from datetime import date
from enum import Enum
from pydantic import BaseModel, Field


class SignalType(str, Enum):
    FUNDING = "FUNDING"
    ACQUISITION = "ACQUISITION"
    LEADERSHIP_CHANGE = "LEADERSHIP_CHANGE"
    FACILITY_EXPANSION = "FACILITY_EXPANSION"
    IPO_PREPARATION = "IPO_PREPARATION"
    ERP_INTENT = "ERP_INTENT"
    NEGATIVE_ERP = "NEGATIVE_ERP"


class ExtractedSignal(BaseModel):
    signal_type: SignalType

    evidence_sentence: str = Field(
        description="Exact sentence from the SEC filing."
    )

    signal_date: date | None = None

    confidence: float = Field(ge=0, le=1)

    explanation: str


class ExtractionResult(BaseModel):
    signals: list[ExtractedSignal] = Field(
        default_factory=list
    )