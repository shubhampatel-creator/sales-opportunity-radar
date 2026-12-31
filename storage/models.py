
from datetime import date, datetime

from sqlalchemy import (
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from storage.database import Base


class Company(Base):
    __tablename__ = "companies"

    company_id: Mapped[str] = mapped_column(String, primary_key=True)
    company_name: Mapped[str] = mapped_column(String, nullable=False)
    sec_cik: Mapped[str | None] = mapped_column(
        String, unique=True, nullable=True
    )
    website_domain: Mapped[str | None] = mapped_column(String)
    industry: Mapped[str | None] = mapped_column(String)
    headquarters_country: Mapped[str | None] = mapped_column(String)

    parent_company_id: Mapped[str | None] = mapped_column(
        ForeignKey("companies.company_id")
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp()
    )

    parent: Mapped["Company | None"] = relationship(
        "Company", remote_side="Company.company_id"
    )

    documents: Mapped[list["Document"]] = relationship(
        back_populates="company"
    )
    signals: Mapped[list["Signal"]] = relationship(
        back_populates="company"
    )
    scores: Mapped[list["Score"]] = relationship(
        back_populates="company"
    )
    feedback: Mapped[list["Feedback"]] = relationship(
        back_populates="company"
    )


class Document(Base):
    __tablename__ = "documents"

    document_id: Mapped[str] = mapped_column(String, primary_key=True)
    company_id: Mapped[str | None] = mapped_column(
        ForeignKey("companies.company_id")
    )
    sec_cik: Mapped[str | None] = mapped_column(String)
    accession_number: Mapped[str | None] = mapped_column(
        String, unique=True
    )
    filing_type: Mapped[str | None] = mapped_column(String)
    title: Mapped[str | None] = mapped_column(String)
    source_url: Mapped[str] = mapped_column(String, nullable=False)
    published_date: Mapped[date | None] = mapped_column(Date)
    document_text: Mapped[str | None] = mapped_column(Text)
    content_hash: Mapped[str | None] = mapped_column(
        String, unique=True
    )
    collected_at: Mapped[datetime | None] = mapped_column(DateTime)
    run_id: Mapped[str | None] = mapped_column(String)

    company: Mapped["Company | None"] = relationship(
        back_populates="documents"
    )
    signals: Mapped[list["Signal"]] = relationship(
        back_populates="document"
    )


class Signal(Base):
    __tablename__ = "signals"

    signal_id: Mapped[str] = mapped_column(String, primary_key=True)
    company_id: Mapped[str | None] = mapped_column(
        ForeignKey("companies.company_id")
    )
    document_id: Mapped[str] = mapped_column(
        ForeignKey("documents.document_id"), nullable=False
    )
    signal_type: Mapped[str] = mapped_column(String, nullable=False)
    signal_date: Mapped[date | None] = mapped_column(Date)
    company_name_raw: Mapped[str | None] = mapped_column(String)
    evidence_sentence: Mapped[str] = mapped_column(Text, nullable=False)
    confidence: Mapped[float | None] = mapped_column(Float)
    extracted_at: Mapped[datetime | None] = mapped_column(DateTime)
    run_id: Mapped[str | None] = mapped_column(String)

    company: Mapped["Company | None"] = relationship(
        back_populates="signals"
    )
    document: Mapped["Document"] = relationship(
        back_populates="signals"
    )


class Score(Base):
    __tablename__ = "scores"

    score_id: Mapped[str] = mapped_column(String, primary_key=True)
    company_id: Mapped[str] = mapped_column(
        ForeignKey("companies.company_id"), nullable=False
    )
    total_score: Mapped[float | None] = mapped_column(Float)
    score_breakdown: Mapped[str | None] = mapped_column(Text)
    calculated_at: Mapped[datetime | None] = mapped_column(DateTime)
    run_id: Mapped[str | None] = mapped_column(String)

    company: Mapped["Company"] = relationship(
        back_populates="scores"
    )


class Feedback(Base):
    __tablename__ = "feedback"

    feedback_id: Mapped[str] = mapped_column(String, primary_key=True)
    company_id: Mapped[str] = mapped_column(
        ForeignKey("companies.company_id"), nullable=False
    )
    feedback_type: Mapped[str | None] = mapped_column(String)
    note: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp()
    )

    company: Mapped["Company"] = relationship(
        back_populates="feedback"
    )


class PipelineRun(Base):
    __tablename__ = "pipeline_runs"

    run_id: Mapped[str] = mapped_column(String, primary_key=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)
    status: Mapped[str | None] = mapped_column(String)

    documents_collected: Mapped[int] = mapped_column(
        Integer, default=0, server_default="0"
    )
    signals_extracted: Mapped[int] = mapped_column(
        Integer, default=0, server_default="0"
    )
    companies_identified: Mapped[int] = mapped_column(
        Integer, default=0, server_default="0"
    )

    estimated_cost: Mapped[float | None] = mapped_column(Float)
    error_message: Mapped[str | None] = mapped_column(Text)
