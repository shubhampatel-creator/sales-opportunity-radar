import os
import re
import time
import hashlib
from datetime import date, datetime, timedelta, timezone

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

from models.raw_document import RawDocument

load_dotenv()


class SECEdgarCollector:

    BASE_URL = "https://www.sec.gov"
    ARCHIVES_URL = f"{BASE_URL}/Archives"

    ALLOWED_FORMS = {"D", "8-K", "S-1"}

    TEXT_EXTENSIONS = (".htm", ".html", ".txt")

    def __init__(self):
        user_agent = os.getenv("SEC_USER_AGENT")

        if not user_agent:
            raise ValueError("SEC_USER_AGENT is missing from .env")

        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": user_agent,
            "Accept-Encoding": "gzip, deflate",
            "Host": "www.sec.gov"
        })

        self.delay = 0.2

    def _get(self, url):
        """Fetch a URL while respecting SEC rate limits."""

        response = self.session.get(url, timeout=30)

        time.sleep(self.delay)

        response.raise_for_status()

        return response

    def _get_daily_index(self, filing_date):
        """Fetch the SEC master index for a particular date."""

        year = filing_date.year
        quarter = (filing_date.month - 1) // 3 + 1

        filename = f"master.{filing_date:%Y%m%d}.idx"

        url = (
            f"{self.ARCHIVES_URL}/edgar/daily-index/"
            f"{year}/QTR{quarter}/{filename}"
        )

        retryable = (429, 500, 502, 503, 504)
        max_attempts = 3

        for attempt in range(max_attempts):
            try:
                response = self.session.get(url, timeout=30)
            except (requests.ConnectionError, requests.Timeout) as exc:
                if attempt == max_attempts - 1:
                    print(f"Skipping {filing_date}: {exc}")
                    return []
                time.sleep(2 ** attempt)
                continue

            time.sleep(self.delay)

            # SEC returns 403/404 for dates with no index (holidays)
            if response.status_code in (403, 404):
                return []

            if response.status_code in retryable:
                if attempt == max_attempts - 1:
                    print(
                        f"Skipping {filing_date}: SEC returned "
                        f"{response.status_code} after {max_attempts} attempts"
                    )
                    return []
                time.sleep(2 ** attempt)  # 1s, 2s backoff
                continue

            response.raise_for_status()
            break

        filings = []

        for line in response.text.splitlines():

            if "|" not in line:
                continue

            parts = line.split("|")

            if len(parts) != 5:
                continue

            cik, company, form, filed_date, filename = parts

            if form not in self.ALLOWED_FORMS:
                continue

            filings.append({
                "cik": cik.zfill(10),
                "company_name": company,
                "form_type": form,
                "filed_date": filed_date,
                "filename": filename
            })

        return filings

    def _extract_text(self, content, form_type):
        """Extract text from the main form and text exhibits only.

        A full submission file bundles every attachment, including
        encoded graphics, PDFs, ZIPs and XBRL data, which are dropped.
        """

        sections = re.findall(
            rb"<DOCUMENT>(.*?)</DOCUMENT>", content, re.DOTALL
        )

        texts = []

        for section in sections:

            header, _, body = section.partition(b"<TEXT>")

            fields = dict(
                re.findall(
                    r"<(TYPE|FILENAME)>([^\r\n]*)",
                    header.decode("latin-1")
                )
            )

            doc_type = fields.get("TYPE", "").strip().upper()
            filename = fields.get("FILENAME", "").strip().lower()

            is_main_form = doc_type == form_type
            is_text_exhibit = (
                doc_type.startswith("EX-")
                and not doc_type.startswith("EX-101")  # XBRL
                and filename.endswith(self.TEXT_EXTENSIONS)
            )

            if not (is_main_form or is_text_exhibit):
                continue

            soup = BeautifulSoup(body, "html.parser")
            text = soup.get_text(separator=" ", strip=True)

            if text:
                texts.append(text)

        return "\n\n".join(texts)

    def _download_filing(self, filing):
        """Download and extract text from an SEC filing."""

        url = f"{self.ARCHIVES_URL}/{filing['filename']}"

        response = self._get(url)

        text = self._extract_text(
            response.content, filing["form_type"]
        )

        if not text:
            raise ValueError(f"Empty filing: {url}")

        accession = (
            filing["filename"]
            .split("/")[-1]
            .removesuffix(".txt")
        )

        document_id = hashlib.sha256(
            url.encode()
        ).hexdigest()

        return RawDocument(
            document_id=document_id,
            company_name=filing["company_name"],
            sec_cik=filing["cik"],
            accession_number=accession,
            filing_type=filing["form_type"],
            published_date=date.fromisoformat(
                filing["filed_date"]
            ),
            source_url=url,
            document_text=text,
            collected_at=datetime.now(timezone.utc)
        )

    def collect(
        self,
        lookback_days=90,
        max_filings=100
    ):
        """Collect SEC filings from the specified lookback period."""

        end_date = date.today()
        start_date = end_date - timedelta(days=lookback_days)

        all_filings = []

        current_date = start_date

        while current_date <= end_date:

            # SEC publishes no daily index on weekends
            if current_date.weekday() >= 5:
                current_date += timedelta(days=1)
                continue

            filings = self._get_daily_index(current_date)

            all_filings.extend(filings)

            current_date += timedelta(days=1)

        # Newest filings first
        all_filings.sort(
            key=lambda x: x["filed_date"],
            reverse=True
        )

        all_filings = all_filings[:max_filings]

        documents = []

        for filing in all_filings:

            try:
                document = self._download_filing(filing)
                documents.append(document)

                print(
                    f"Collected: {document.company_name} "
                    f"| {document.filing_type}"
                )

            except requests.RequestException as exc:
                print(
                    f"Download failed: {filing['filename']} "
                    f"| {exc}"
                )

            except Exception as exc:
                print(
                    f"Processing failed: {filing['filename']} "
                    f"| {exc}"
                )

        return documents
