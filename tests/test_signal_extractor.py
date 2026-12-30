from collectors.sec_edgar import SECEdgarCollector
from extraction.signal_extractor import SignalExtractor

collector = SECEdgarCollector()

documents = collector.collect(
    lookback_days=90,
    max_filings=20
)

extractor = SignalExtractor()

for document in documents:

    print(f"\nProcessing: {document.company_name}")

    try:
        result = extractor.extract(document)
    except Exception as exc:
        print(f"Extraction failed: {type(exc).__name__}: {exc}")
        continue

    print("Signals found:", len(result.signals))

    for signal in result.signals:
        print("\nType:", signal.signal_type.value)
        print("Evidence:", signal.evidence_sentence)
        print("Date:", signal.signal_date)
        print("Confidence:", signal.confidence)
        print("Explanation:", signal.explanation)