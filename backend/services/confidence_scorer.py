import re
from difflib import SequenceMatcher


class ConfidenceScorerService:
    def __init__(self):
        self.field_weights = {
            "case_number": 0.15,
            "date_of_order": 0.15,
            "key_directions": 0.30,
            "parties": 0.15,
            "timelines": 0.15,
            "petitioner": 0.075,
            "respondent": 0.075
        }

    def score_extraction(self, field_name: str, field_value: any, source_text: str) -> float:
        """Score individual field extraction"""
        if field_value is None or (isinstance(field_value, str) and field_value.strip() == ""):
            return 0.1

        if field_name == "case_number":
            return self._score_case_number(field_value, source_text)
        elif field_name == "date_of_order":
            return self._score_date(field_value, source_text)
        elif field_name in ["petitioner", "respondent"]:
            return self._score_party_name(field_value, source_text)
        elif field_name == "key_directions":
            return self._score_list_field(field_value, source_text)
        elif field_name == "court_name":
            return self._score_court_name(field_value, source_text)
        else:
            return self._score_text_field(field_value, source_text)

    def _score_case_number(self, case_number: str, source_text: str) -> float:
        """Score case number extraction"""
        if case_number in source_text:
            return 0.95
        
        # Check for partial match with common patterns
        pattern = r'[A-Z]+\.?P?\(?\w\)?\.?\s*\d+/\d{4}'
        if re.search(pattern, source_text):
            return 0.85
        
        return 0.5

    def _score_date(self, date_str: str, source_text: str) -> float:
        """Score date extraction"""
        if date_str in source_text:
            return 0.92
        
        # Check for date patterns
        date_pattern = r'\d{1,2}[-/]\d{1,2}[-/]\d{4}|\d{4}[-/]\d{1,2}[-/]\d{1,2}'
        if re.search(date_pattern, source_text):
            return 0.75
        
        return 0.4

    def _score_party_name(self, party_name: str, source_text: str) -> float:
        """Score party name extraction"""
        if not party_name or len(party_name) < 3:
            return 0.2
        
        # Check for exact match
        if party_name in source_text:
            return 0.9
        
        # Check for partial match (first few words)
        first_words = " ".join(party_name.split()[:3])
        if first_words in source_text:
            return 0.75
        
        # String similarity
        similarity = self._string_similarity(party_name, source_text)
        return 0.4 + (similarity * 0.4)

    def _score_court_name(self, court_name: str, source_text: str) -> float:
        """Score court name extraction"""
        court_keywords = ["Court", "Tribunal", "Board", "Commission"]
        
        if court_name in source_text:
            return 0.93
        
        if any(keyword in court_name for keyword in court_keywords):
            return 0.80
        
        return 0.5

    def _score_list_field(self, field_value: list, source_text: str) -> float:
        """Score list field extraction"""
        if not field_value or len(field_value) == 0:
            return 0.1
        
        # Score based on number of items and their presence in text
        found_items = 0
        for item in field_value:
            if isinstance(item, dict):
                item_text = item.get("direction_text", "") or item.get("event", "")
            else:
                item_text = str(item)
            
            # Check if content from item appears in source
            if item_text[:50] in source_text:
                found_items += 1
        
        return min(0.9, (found_items / len(field_value)) * 0.95)

    def _score_text_field(self, field_value: str, source_text: str) -> float:
        """Score general text field"""
        if isinstance(field_value, str) and len(field_value) < 10:
            return 0.5
        
        # Check for presence in source
        if str(field_value)[:30] in source_text:
            return 0.88
        
        # String similarity check
        similarity = self._string_similarity(str(field_value), source_text)
        return 0.4 + (similarity * 0.45)

    def _string_similarity(self, text1: str, text2: str) -> float:
        """Calculate string similarity ratio"""
        return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()

    def get_confidence_label(self, score: float) -> str:
        """Get confidence label from score"""
        if score > 0.85:
            return "HIGH"
        elif score >= 0.6:
            return "MEDIUM"
        else:
            return "LOW"

    def get_overall_confidence(self, field_scores: dict) -> float:
        """Calculate overall confidence from field scores"""
        if not field_scores:
            return 0.0
        
        weighted_sum = 0.0
        total_weight = 0.0
        
        for field_name, score in field_scores.items():
            weight = self.field_weights.get(field_name, 0.10)
            weighted_sum += score * weight
            total_weight += weight
        
        if total_weight == 0:
            return sum(field_scores.values()) / len(field_scores)
        
        return weighted_sum / total_weight
