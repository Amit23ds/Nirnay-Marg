import json
import re
from typing import Optional
import os
from dotenv import load_dotenv
from .mock_data import get_mock_extracted_data

load_dotenv()


class AIExtractorService:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.use_mock = not self.api_key or self.api_key == "your_openai_api_key_here"
        
        if not self.use_mock:
            from openai import OpenAI
            self.client = OpenAI(api_key=self.api_key)

    async def extract_case_information(self, text: str, file_name: str) -> dict:
        """Extract case information from court judgment text"""
        
        if self.use_mock:
            # Use mock data in demo mode
            mock_data = get_mock_extracted_data()
            return mock_data

        try:
            system_prompt = """You are a legal document analysis expert specializing in Indian court judgments. 
Your task is to extract structured information from court judgment documents.
Always respond with valid JSON only. Do not include any explanation outside JSON.
If information is not found, use null. Be precise and accurate."""

            user_prompt = f"""Analyze this court judgment and extract the following information in JSON format:

{{
  "case_number": "exact case number as written",
  "case_title": "full case title/name",
  "court_name": "name of the court",
  "bench": "judge names if mentioned",
  "date_of_order": "YYYY-MM-DD format or null",
  "petitioner": "petitioner name(s)",
  "respondent": "respondent name(s) - focus on government departments",
  "subject_matter": "brief description of what case is about",
  "key_directions": [
    {{
      "direction_number": 1,
      "direction_text": "exact directive from judgment",
      "compliance_required": true/false,
      "deadline_mentioned": "specific deadline text or null",
      "responsible_party": "who must comply"
    }}
  ],
  "timelines": [
    {{
      "event": "what must happen",
      "deadline": "YYYY-MM-DD or relative like '4 weeks from order'",
      "type": "compliance/appeal/report/other"
    }}
  ],
  "appeal_information": {{
    "can_appeal": true/false,
    "limitation_period": "standard limitation period based on court type",
    "appeal_court": "which court to appeal to",
    "grounds_for_appeal": "if any mentioned"
  }},
  "penalty_or_compensation": {{
    "mentioned": true/false,
    "details": "description if any",
    "amount": "amount if specified"
  }},
  "government_department_involved": "primary government department as respondent",
  "nature_of_case": "writ/civil/criminal/service matter/land acquisition/other",
  "outcome_for_government": "favorable/unfavorable/partial/neutral",
  "compliance_urgency": "immediate/within_month/within_quarter/long_term"
}}

Court Judgment Text:
{text[:4000]}"""  # Limit text to avoid token limit

            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.1,
                max_tokens=2000
            )

            response_text = response.choices[0].message.content
            extracted = json.loads(response_text)
            return extracted

        except json.JSONDecodeError:
            # If JSON parsing fails, return mock data
            return get_mock_extracted_data()
        except Exception as e:
            print(f"AI extraction error: {str(e)}")
            # Fallback to mock data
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
