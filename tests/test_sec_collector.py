import sys
from pathlib import Path

# Allow running this file directly: python tests/test_sec_collector.py
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from collectors.sec_edgar import SECEdgarCollector

collector = SECEdgarCollector()

documents = collector.collect(
    lookback_days=90,
    max_filings=10
)

print("\nCollection summary")
print("------------------")
print("Documents collected:", len(documents))

for document in documents[:3]:
    print("\nCompany:", document.company_name)
    print("CIK:", document.sec_cik)
    print("Filing:", document.filing_type)
    print("Date:", document.published_date)
    print("URL:", document.source_url)
    print("Text length:", len(document.document_text))
