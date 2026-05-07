"""AI extractor using AWS Bedrock (Anthropic Claude) via boto3.

Replaces previous OpenAI usage. Keeps same public interface and mock fallback.
"""

import json
import re
import os
from typing import Optional
from dotenv import load_dotenv
from .mock_data import get_mock_extracted_data

load_dotenv()


class AIExtractorService:
    def __init__(self):
        # AWS Bedrock credentials
        self.aws_region = os.getenv("AWS_REGION")
        self.aws_access_key = os.getenv("AWS_ACCESS_KEY_ID")
        self.aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
        self.model_id = os.getenv("BEDROCK_MODEL_ID", "us.anthropic.claude-opus-4-6-v1:0")

        # Use mock if AWS credentials are missing
        self.use_mock = not (self.aws_region and self.aws_access_key and self.aws_secret_key)

        if not self.use_mock:
            import boto3
            from botocore.config import Config

            session = boto3.session.Session(
                aws_access_key_id=self.aws_access_key,
                aws_secret_access_key=self.aws_secret_key,
                region_name=self.aws_region
            )
            self.client = session.client('bedrock', config=Config(retries={'max_attempts': 3}))

    async def extract_case_information(self, text: str, file_name: str) -> dict:
        """Extract case information from court judgment text using AWS Bedrock (Anthropic Claude).
        Keeps the same JSON output interface as before.
        """

        if self.use_mock:
            return get_mock_extracted_data()

        try:
            prompt = (
                "You are a legal document analysis expert specializing in Indian court judgments.\n"
                "Extract structured information from the following court judgment.\n"
                "Return ONLY valid JSON. If a field is missing, use null. Do not include any explanation.\n\n"
                "Fields to extract:\n"
                "case_number, case_title, court_name, bench, date_of_order (YYYY-MM-DD), petitioner, respondent, "
                "subject_matter, key_directions (list with direction_number, direction_text, compliance_required, "
                "deadline_mentioned, responsible_party, page_number, char_offset), timelines, appeal_information, "
                "penalty_or_compensation, government_department_involved, nature_of_case, outcome_for_government, "
                "compliance_urgency\n\n"
            )

            # Limit input size to avoid very large payloads
            payload_text = text[:35000]
            full_prompt = prompt + "Court Judgment Text:\n" + payload_text

            body = json.dumps({
                "input": full_prompt,
                "max_tokens_to_sample": 2000,
                "temperature": 0.1
            }).encode("utf-8")

            response = self.client.invoke_model(
                modelId=self.model_id,
                contentType='application/json',
                accept='application/json',
                body=body
            )

            # Read response body
            resp_bytes = response.get('body')
            if hasattr(resp_bytes, 'read'):
                resp_text = resp_bytes.read().decode('utf-8')
            else:
                resp_text = resp_bytes.decode('utf-8') if isinstance(resp_bytes, (bytes, bytearray)) else str(resp_bytes)

            # Try to extract JSON from response text
            try:
                extracted = json.loads(resp_text)
            except Exception:
                # Some Bedrock models return a wrapper with 'output' or 'outputs' or raw text
                # Attempt to find first JSON object in the text
                start = resp_text.find('{')
                end = resp_text.rfind('}')
                if start != -1 and end != -1 and end > start:
                    json_sub = resp_text[start:end+1]
                    extracted = json.loads(json_sub)
                else:
                    # Fallback to mock
                    return get_mock_extracted_data()

            return extracted

        except json.JSONDecodeError:
            return get_mock_extracted_data()
        except Exception as e:
            print(f"AI extraction error (Bedrock): {str(e)}")
            return get_mock_extracted_data()

    async def calculate_confidence(self, extracted_data: dict, source_text: str) -> dict:
        """Calculate confidence scores for each extracted field"""
        confidence_scores = {}

        # Case number
        if extracted_data.get("case_number"):
            if extracted_data["case_number"] in source_text:
                confidence_scores["case_number"] = 0.95
            else:
                confidence_scores["case_number"] = 0.65

        # Case title
        if extracted_data.get("case_title"):
            if extracted_data["case_title"] in source_text:
                confidence_scores["case_title"] = 0.9
            else:
                confidence_scores["case_title"] = 0.7

        # Court name
        if extracted_data.get("court_name"):
            if extracted_data["court_name"] in source_text:
                confidence_scores["court_name"] = 0.92
            else:
                confidence_scores["court_name"] = 0.6

        # Date of order
        if extracted_data.get("date_of_order"):
            date_pattern = r'\d{4}-\d{2}-\d{2}'
            if re.search(date_pattern, source_text):
                confidence_scores["date_of_order"] = 0.9
            else:
                confidence_scores["date_of_order"] = 0.5

        # Parties
        if extracted_data.get("petitioner"):
            if extracted_data["petitioner"][:20] in source_text:
                confidence_scores["petitioner"] = 0.88
            else:
                confidence_scores["petitioner"] = 0.65

        if extracted_data.get("respondent"):
            if extracted_data["respondent"][:20] in source_text:
                confidence_scores["respondent"] = 0.87
            else:
                confidence_scores["respondent"] = 0.64

        # Key directions
        if extracted_data.get("key_directions"):
            confidence_scores["key_directions"] = 0.85

        # Timelines
        if extracted_data.get("timelines"):
            confidence_scores["timelines"] = 0.82

        # Appeal information
        if extracted_data.get("appeal_information"):
            confidence_scores["appeal_information"] = 0.75

        # Penalty/compensation
        if extracted_data.get("penalty_or_compensation"):
            confidence_scores["penalty_or_compensation"] = 0.8

        # Government department
        if extracted_data.get("government_department_involved"):
            confidence_scores["government_department_involved"] = 0.78

        return confidence_scores

    def _verify_extraction(self, extracted: dict, source_text: str) -> dict:
        """Cross-verify key fields against source text"""
        verified = extracted.copy()

        # Verify case number appears in source
        if extracted.get("case_number") and extracted["case_number"] not in source_text:
            verified["_warnings"] = ["Case number not found in source text"]

        # Verify court name
        if extracted.get("court_name") and extracted["court_name"] not in source_text:
            if "_warnings" not in verified:
                verified["_warnings"] = []
            verified["_warnings"].append("Court name not clearly found in source")

        return verified
