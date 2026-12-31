import re
import unicodedata


LEGAL_SUFFIXES = [
    "incorporated",
    "corporation",
    "limited",
    "company",
    "inc",
    "corp",
    "llc",
    "ltd",
    "plc",
    "lp",
    "llp"
]


def normalize_company_name(name: str) -> str:

    if not name:
        return ""

    # Normalize unicode characters
    name = unicodedata.normalize("NFKD", name)

    # Convert to lowercase
    name = name.lower()

    # Remove punctuation
    name = re.sub(r"[^a-z0-9\s]", " ", name)

    # Remove legal suffixes
    tokens = name.split()

    while tokens and tokens[-1] in LEGAL_SUFFIXES:
        tokens.pop()

    # Remove leading "the"
    if tokens and tokens[0] == "the":
        tokens.pop(0)

    # Normalize whitespace
    return " ".join(tokens)