from datetime import datetime, timedelta
from typing import Optional


class ActionPlanGeneratorService:
    def __init__(self):
        self.action_type_mapping = {
            "quash": "file_appeal",
            "set aside": "file_appeal",
            "pay": "pay_compensation",
            "compensate": "pay_compensation",
            "produce": "submit_report",
            "submit": "submit_report",
            "report": "submit_report",
            "reinstate": "comply_with_order",
            "restore": "comply_with_order",
            "consider": "internal_review",
            "decide": "internal_review",
            "review": "internal_review",
        }

    async def generate_action_plan(self, extracted_data: dict, case_record_id: str) -> list:
        """Generate action plans from extracted data"""
        action_plans = []

        # Process each key direction
        if extracted_data.get("key_directions"):
            for direction in extracted_data["key_directions"]:
                action_plan = self._create_action_plan_from_direction(
                    direction, extracted_data, case_record_id
                )
                action_plans.append(action_plan)

        # Add appeal action if recommended
        if extracted_data.get("appeal_information", {}).get("can_appeal") and \
           extracted_data.get("outcome_for_government") == "unfavorable":
            appeal_plan = self._create_appeal_action_plan(extracted_data, case_record_id)
            if appeal_plan:
                action_plans.append(appeal_plan)

        return action_plans

    def _create_action_plan_from_direction(self, direction: dict, extracted_data: dict, case_record_id: str) -> dict:
        """Create an action plan from a single direction"""
        direction_text = direction.get("direction_text", "").lower()
        
        # Determine action type
        action_type = self._determine_action_type(direction_text)
        
        # Determine priority
        priority = self._determine_priority(direction, extracted_data)
        
        # Calculate deadline
        deadline_date, deadline_days = self._calculate_deadline(direction, extracted_data)
        
        # Determine responsible department
        responsible_dept = self._determine_responsible_department(direction, extracted_data)

        # Determine appeal recommendation: default to 'Comply' unless direction suggests appeal
        appeal_recommendation = "Comply"
        if "quash" in direction_text or "set aside" in direction_text or extracted_data.get("outcome_for_government") == "unfavorable":
            appeal_recommendation = "File Appeal"

        compliance_deadline = None
        if deadline_date:
            compliance_deadline = deadline_date

        return {
            "case_record_id": case_record_id,
            "action_type": action_type,
            "action_description": direction.get("direction_text", ""),
            "responsible_department": responsible_dept,
            "responsible_authority": responsible_dept,
            "responsible_officer": None,
            "priority": priority,
            "deadline_date": deadline_date,
            "deadline_days": deadline_days,
            "limitation_period": None,
            "appeal_court": None,
            "is_appeal_recommended": False,
            "appeal_reason": None,
            "appeal_recommendation": appeal_recommendation,
            "appeal_limitation_period": extracted_data.get("appeal_information", {}).get("limitation_period"),
            "compliance_deadline": compliance_deadline,
            "specific_steps": self._generate_specific_steps(action_type, direction),
            "ai_confidence": 0.85
        }

    def _determine_action_type(self, direction_text: str) -> str:
        """Determine action type from direction text"""
        for keyword, action_type in self.action_type_mapping.items():
            if keyword in direction_text:
                return action_type
        return "comply_with_order"

    def _determine_priority(self, direction: dict, extracted_data: dict) -> str:
        """Determine priority level"""
        # Check for compensation
        if extracted_data.get("penalty_or_compensation", {}).get("mentioned"):
            return "critical"
        
        # Check deadline
        deadline = direction.get("deadline_mentioned", "").lower()
        if "immediately" in deadline or "forthwith" in deadline:
            return "critical"
        if "30 days" in deadline or "within a month" in deadline:
            return "high"
        if "90 days" in deadline or "within 3 months" in deadline:
            return "medium"
        
        return "high" if "compliance" in direction.get("direction_text", "").lower() else "medium"

    def _calculate_deadline(self, direction: dict, extracted_data: dict) -> tuple:
        """Calculate deadline date and days"""
        order_date_str = extracted_data.get("date_of_order")
        deadline_text = direction.get("deadline_mentioned", "")

        if not order_date_str:
            return None, None

        try:
            order_date = datetime.strptime(order_date_str, "%Y-%m-%d").date()
        except:
            return None, None

        deadline_days = 30  # Default
        
        if "immediately" in deadline_text.lower() or "forthwith" in deadline_text.lower():
            deadline_days = 7
        elif "30 days" in deadline_text:
            deadline_days = 30
        elif "45 days" in deadline_text:
            deadline_days = 45
        elif "60 days" in deadline_text:
            deadline_days = 60
        elif "90 days" in deadline_text:
            deadline_days = 90
        elif "120 days" in deadline_text:
            deadline_days = 120

        deadline_date = order_date + timedelta(days=deadline_days)
        
        return str(deadline_date), deadline_days

    def _determine_responsible_department(self, direction: dict, extracted_data: dict) -> str:
        """Determine responsible department"""
        respondent = extracted_data.get("respondent", "")
        if "State" in respondent or "Government" in respondent:
            # Extract state/government name
            return respondent.split(" vs ")[0].strip() if " vs " in respondent else respondent
        
        # Fallback to government department involved
        return extracted_data.get("government_department_involved", "Government Department")

    def _generate_specific_steps(self, action_type: str, direction: dict) -> str:
        """Generate specific action steps"""
        steps = {
            "comply_with_order": [
                "1. Thoroughly review the court order",
                "2. Identify all compliance requirements",
                "3. Develop implementation strategy",
                "4. Allocate resources and responsibilities",
                "5. Monitor progress and document compliance"
            ],
            "file_appeal": [
                "1. Consult with legal team on appeal merits",
                "2. Prepare appeal petition/SLP",
                "3. Gather supporting documents",
                "4. File appeal within limitation period",
                "5. Prepare for hearing"
            ],
            "pay_compensation": [
                "1. Verify compensation amount and beneficiary",
                "2. Prepare financial documentation",
                "3. Coordinate with Finance Department",
                "4. Process payment through proper channels",
                "5. Obtain receipt and proof of transfer"
            ],
            "submit_report": [
                "1. Identify report requirements",
                "2. Collect relevant data and information",
                "3. Prepare comprehensive report",
                "4. Internal review and approval",
                "5. Submit to court by deadline"
            ],
            "internal_review": [
                "1. Constitute review/inquiry committee",
                "2. Define scope and timeline",
                "3. Collect evidence and conduct interviews",
                "4. Analyze findings",
                "5. Submit report with recommendations"
            ],
            "seek_clarification": [
                "1. Identify ambiguous points in order",
                "2. Prepare clarification petition",
                "3. File petition before court",
                "4. Attend hearing",
                "5. Implement based on clarification"
            ]
        }
        
        step_list = steps.get(action_type, steps["comply_with_order"])
        return "\n".join(step_list)

    def _create_appeal_action_plan(self, extracted_data: dict, case_record_id: str) -> Optional[dict]:
        """Create appeal action plan if needed"""
        appeal_info = extracted_data.get("appeal_information", {})
        
        if not appeal_info.get("can_appeal"):
            return None

        order_date_str = extracted_data.get("date_of_order")
        deadline_days = 90  # Default for most appeals

        if "High Court" in extracted_data.get("court_name", ""):
            deadline_days = 90  # 90 days for Supreme Court SLP
        elif "District Court" in extracted_data.get("court_name", ""):
            deadline_days = 30  # 30 days for High Court appeal

        deadline_date = None
        if order_date_str:
            try:
                order_date = datetime.strptime(order_date_str, "%Y-%m-%d").date()
                deadline_date = str(order_date + timedelta(days=deadline_days))
            except:
                pass

        return {
            "case_record_id": case_record_id,
            "action_type": "file_appeal",
            "action_description": f"File appeal to {appeal_info.get('appeal_court', 'higher court')} against the judgment",
            "responsible_department": extracted_data.get("respondent", "Government"),
            "responsible_officer": None,
            "responsible_authority": extracted_data.get("government_department_involved", "Government"),
            "priority": "high",
            "deadline_date": deadline_date,
            "deadline_days": deadline_days,
            "limitation_period": appeal_info.get("limitation_period"),
            "appeal_court": appeal_info.get("appeal_court"),
            "is_appeal_recommended": True,
            "appeal_reason": appeal_info.get("grounds_for_appeal", ""),
            "appeal_recommendation": "File Appeal",
            "appeal_limitation_period": appeal_info.get("limitation_period"),
            "compliance_deadline": deadline_date,
            "specific_steps": "\n".join([
                "1. Consult with senior legal counsel",
                "2. Review judgment and identify appeal grounds",
                "3. Prepare appeal petition/SLP",
                "4. Compile supporting documents",
                "5. File within limitation period",
                "6. Prepare for hearing in appellate court"
            ]),
            "ai_confidence": 0.8
        }
