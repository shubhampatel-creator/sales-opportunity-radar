import re
import unicodedata


# Typographic variants mapped to one plain form
CHARACTER_MAP = str.maketrans({
    "“": '"', "”": '"', "„": '"',
    "‘": "'", "’": "'", "‚": "'",
    "‐": "-", "‑": "-", "‒": "-", "–": "-", "—": "-", "−": "-",
    "\u200b": None, "\u200c": None, "\u200d": None,
    "\ufeff": None, "\u00ad": None,
})


def normalize_text(text):
    """Reduce text to a form where only the wording matters.

    Whitespace is removed rather than collapsed, because extracting text
    from HTML can add spaces around inline tags, even within a word.
    """

    text = text.translate(CHARACTER_MAP)
    text = unicodedata.normalize("NFKC", text)

    return re.sub(r"\s+", "", text)


def validate_evidence(document_text, signals):

    valid_signals = []
    rejected_signals = []

    normalized_document = normalize_text(document_text)

    for signal in signals:

        evidence = normalize_text(signal.evidence_sentence)

        if evidence and evidence in normalized_document:
            valid_signals.append(signal)
        else:
            rejected_signals.append(signal)

    return valid_signals, rejected_signals
