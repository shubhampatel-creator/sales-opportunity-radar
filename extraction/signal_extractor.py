import os

from anthropic import Anthropic
from dotenv import load_dotenv

from extraction.schemas import ExtractionResult
from extraction.prompts import SYSTEM_PROMPT
from extraction.evidence_validator import validate_evidence


load_dotenv()


class SignalExtractor:

    def __init__(self):

        api_key = os.getenv("ANTHROPIC_API_KEY")

        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY is missing")

        self.model = os.getenv(
            "CLAUDE_MODEL",
            "claude-haiku-5-5"
        )

        self.client = Anthropic(api_key=api_key)

    def extract(self, document):

        user_prompt = f"""
        Filing information:

        Company: {document.company_name}
        CIK: {document.sec_cik}
        Filing type: {document.filing_type}
        Filing date: {document.published_date}

        SEC filing text:

        <document>
        {document.document_text}
        </document>

        Extract all relevant business signals.
        """

        response = self.client.messages.parse(
            model=self.model,
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            output_format=ExtractionResult
        )

        result = response.parsed_output

        if result is None:
            raise ValueError("Claude returned no parsed output")

        valid, rejected = validate_evidence(
            document.document_text,
            result.signals
        )

        if rejected:
            print(
                f"Rejected {len(rejected)} signals "
                "because evidence could not be verified."
            )

            for signal in rejected:
                print(
                    f"  Rejected {signal.signal_type.value}: "
                    f"{signal.evidence_sentence}"
                )

        result.signals = valid

        return result