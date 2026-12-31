
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from storage.database import Base
from storage.repositories import CompanyRepository
from matching.company_matcher import CompanyMatcher
from models.raw_document import RawDocument


@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")

    Base.metadata.create_all(engine)

    TestingSession = sessionmaker(bind=engine)

    with TestingSession() as session:
        yield session

    engine.dispose()


def make_document(company_name, cik):
    from datetime import date, datetime

    return RawDocument(
        document_id="doc-001",
        company_name=company_name,
        sec_cik=cik,
        accession_number="0000320193-26-000001",
        filing_type="8-K",
        published_date=date.today(),
        source_url="https://www.sec.gov/example",
        document_text="Test filing",
        collected_at=datetime.now()
    )


def test_creates_new_company(db_session):
    repo = CompanyRepository(db_session)
    matcher = CompanyMatcher(repo)

    document = make_document("The Coca-Cola Company", "21344")

    company_id = matcher.match(document)
    db_session.commit()

    company = repo.get_by_id(company_id)

    assert company is not None
    assert company.company_name == "coca cola"
    assert company.sec_cik == "0000021344"


def test_returns_existing_company(db_session):
    repo = CompanyRepository(db_session)
    matcher = CompanyMatcher(repo)

    document = make_document("Apple Inc.", "320193")

    first_id = matcher.match(document)
    db_session.commit()

    second_id = matcher.match(document)

    assert first_id == second_id


def test_invalid_cik(db_session):
    matcher = CompanyMatcher(CompanyRepository(db_session))

    document = make_document("Apple Inc.", "ABC123")

    with pytest.raises(ValueError):
        matcher.match(document)


def test_empty_company_name(db_session):
    matcher = CompanyMatcher(CompanyRepository(db_session))

    document = make_document("   ", "320193")

    with pytest.raises(ValueError):
        matcher.match(document)