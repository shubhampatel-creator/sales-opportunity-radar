def validate_evidence(document_text, signals):

    valid_signals = []
    rejected_signals = []

    for signal in signals:

        evidence = signal.evidence_sentence.strip()

        if evidence and evidence in document_text:
            valid_signals.append(signal)
        else:
            rejected_signals.append(signal)

    return valid_signals, rejected_signals