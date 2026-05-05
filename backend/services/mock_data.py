"""Mock data for demo/testing when AI is unavailable"""

MOCK_CASE_DATA = {
    "case_1": {
        "case_number": "W.P.(C) 12345/2023",
        "case_title": "Rajesh Kumar vs. State of Delhi",
        "court_name": "High Court of Delhi",
        "bench": "Justice A. K. Misra, Justice P. Kumar",
        "date_of_order": "2023-06-15",
        "petitioner": "Rajesh Kumar",
        "respondent": "State of Delhi and Others",
        "subject_matter": "Writ petition challenging illegal detention and seeking compensation",
        "key_directions": [
            {
                "direction_number": 1,
                "direction_text": "The State shall release the petitioner immediately and pay compensation of Rs. 5,00,000",
                "compliance_required": True,
                "deadline_mentioned": "Within 30 days",
                "responsible_party": "State of Delhi"
            },
            {
                "direction_number": 2,
                "direction_text": "An internal inquiry shall be conducted against the concerned police officers",
                "compliance_required": True,
                "deadline_mentioned": "Within 60 days",
                "responsible_party": "Police Department"
            }
        ],
        "timelines": [
            {
                "event": "Release petitioner and pay compensation",
                "deadline": "30 days from order",
                "type": "compliance"
            },
            {
                "event": "Submit inquiry report",
                "deadline": "60 days from order",
                "type": "report"
            }
        ],
        "appeal_information": {
            "can_appeal": True,
            "limitation_period": "90 days for Special Leave Petition to Supreme Court",
            "appeal_court": "Supreme Court of India",
            "grounds_for_appeal": "If State dissatisfied with compensation amount"
        },
        "penalty_or_compensation": {
            "mentioned": True,
            "details": "Compensation for illegal detention and suffering",
            "amount": "Rs. 5,00,000"
        },
        "government_department_involved": "State of Delhi / Police Department",
        "nature_of_case": "writ",
        "outcome_for_government": "unfavorable",
        "compliance_urgency": "immediate"
    },
    "case_2": {
        "case_number": "SA 2456/2023",
        "case_title": "Ministry of Environment vs. Green Earth Association",
        "court_name": "National Green Tribunal",
        "bench": "Hon'ble Chairperson Dr. S.P. Wahi",
        "date_of_order": "2023-08-20",
        "petitioner": "Green Earth Association",
        "respondent": "Ministry of Environment, Forest and Climate Change",
        "subject_matter": "Environmental pollution and industrial discharge regulations",
        "key_directions": [
            {
                "direction_number": 1,
                "direction_text": "The Ministry shall conduct a comprehensive environmental audit of all industrial units in the region",
                "compliance_required": True,
                "deadline_mentioned": "Within 120 days",
                "responsible_party": "Ministry of Environment"
            },
            {
                "direction_number": 2,
                "direction_text": "Stricter norms for industrial discharge shall be implemented",
                "compliance_required": True,
                "deadline_mentioned": "Within 45 days",
                "responsible_party": "Ministry of Environment"
            }
        ],
        "timelines": [
            {
                "event": "Implement stricter discharge norms",
                "deadline": "45 days from order",
                "type": "compliance"
            },
            {
                "event": "Submit audit report",
                "deadline": "120 days from order",
                "type": "report"
            }
        ],
        "appeal_information": {
            "can_appeal": True,
            "limitation_period": "90 days to Supreme Court",
            "appeal_court": "Supreme Court of India",
            "grounds_for_appeal": "If new environmental concerns arise"
        },
        "penalty_or_compensation": {
            "mentioned": False,
            "details": None,
            "amount": None
        },
        "government_department_involved": "Ministry of Environment, Forest and Climate Change",
        "nature_of_case": "civil",
        "outcome_for_government": "partially_unfavorable",
        "compliance_urgency": "within_month"
    }
}


def get_mock_extracted_data(case_id: str = "case_1") -> dict:
    """Get mock extracted data for testing"""
    return MOCK_CASE_DATA.get(case_id, MOCK_CASE_DATA["case_1"])


def get_mock_action_plans(case_id: str = "case_1") -> list:
    """Get mock action plans based on case"""
    if case_id == "case_1":
        return [
            {
                "action_type": "pay_compensation",
                "action_description": "Release the petitioner immediately and transfer compensation amount of Rs. 5,00,000 to the designated bank account",
                "responsible_department": "State Finance Department / Police Department",
                "responsible_officer": "Additional Chief Secretary",
                "priority": "critical",
                "deadline_date": "2023-07-15",
                "deadline_days": 30,
                "limitation_period": None,
                "appeal_court": None,
                "is_appeal_recommended": False,
                "specific_steps": "1. Issue release order immediately\n2. Prepare compensation voucher\n3. Coordinate with Finance Department\n4. Process payment within 7 days",
                "ai_confidence": 0.95
            },
            {
                "action_type": "internal_review",
                "action_description": "Conduct internal inquiry against police officers involved in detention",
                "responsible_department": "Police Department",
                "responsible_officer": "Police Commissioner",
                "priority": "high",
                "deadline_date": "2023-08-14",
                "deadline_days": 60,
                "limitation_period": None,
                "appeal_court": None,
                "is_appeal_recommended": False,
                "specific_steps": "1. Appoint inquiry committee\n2. Collect evidence and statements\n3. Complete inquiry proceedings\n4. Submit report to court",
                "ai_confidence": 0.88
            }
        ]
    else:
        return [
            {
                "action_type": "comply_with_order",
                "action_description": "Implement stricter environmental discharge norms for all industrial units",
                "responsible_department": "Ministry of Environment, Forest and Climate Change",
                "responsible_officer": "Secretary",
                "priority": "high",
                "deadline_date": "2023-10-04",
                "deadline_days": 45,
                "limitation_period": None,
                "appeal_court": None,
                "is_appeal_recommended": False,
                "specific_steps": "1. Formulate revised discharge standards\n2. Issue notification\n3. Conduct training for inspectors\n4. Ensure compliance",
                "ai_confidence": 0.92
            }
        ]
