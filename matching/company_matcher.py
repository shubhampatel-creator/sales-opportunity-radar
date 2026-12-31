import sqlite3
import uuid

from models.raw_document import RawDocument
from matching.normalizer import normalize_company_name


class CompanyMatcher:
    def __init__(self, db_connection: sqlite3.Connection):
        self.conn = db_connection

    def match(self, document: RawDocument) -> str:
        cik = self._normalize_cik(document.sec_cik)

        if not document.company_name.strip():
            raise ValueError("Company name cannot be empty.")

        # 1. Look for an existing company using SEC CIK
        cursor = self.conn.cursor()

        cursor.execute(
            """
            SELECT company_id
            FROM companies
            WHERE sec_cik = ?
            """,
            (cik,)
        )

        result = cursor.fetchone()

        if result:
            return result[0]

        # 2. Create a new company record
        company_id = str(uuid.uuid4())
        company_name = normalize_company_name(document.company_name)

        if not company_name:
            raise ValueError("Normalized company name cannot be empty.")

        try:
            cursor.execute(
                """
                INSERT INTO companies (
                    company_id,
                    company_name,
                    sec_cik
                )
                VALUES (?, ?, ?)
                """,
                (company_id, company_name, cik)
            )

            self.conn.commit()
            return company_id

        except sqlite3.IntegrityError:
            self.conn.rollback()

            # Another process may have inserted this CIK concurrently.
            cursor.execute(
                """
                SELECT company_id
                FROM companies
                WHERE sec_cik = ?
                """,
                (cik,)
            )

            result = cursor.fetchone()

            if result:
                return result[0]

            raise

    @staticmethod
    def _normalize_cik(cik: str) -> str:
        cik = str(cik).strip()

        if not cik.isdigit():
            raise ValueError(f"Invalid SEC CIK: {cik}")

        return cik.zfill(10)