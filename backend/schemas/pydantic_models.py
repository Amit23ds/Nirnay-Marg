from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, datetime
from enum import Enum
from uuid import UUID


class ConfidenceLevel(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class VerificationStatusEnum(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    EDITED = "edited"
    REJECTED = "rejected"


class ActionTypeEnum(str, Enum):
    COMPLY_WITH_ORDER = "comply_with_order"
    FILE_APPEAL = "file_appeal"
    SEEK_CLARIFICATION = "seek_clarification"
    INTERNAL_REVIEW = "internal_review"
    PAY_COMPENSATION = "pay_compensation"
    SUBMIT_REPORT = "submit_report"
    NO_ACTION_REQUIRED = "no_action_required"


class PriorityEnum(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


# Case Record Schemas
class CaseRecordCreate(BaseModel):
    case_number: str
    case_title: Optional[str] = None
    court_name: Optional[str] = None
    pdf_file_name: str


class CaseRecordResponse(BaseModel):
    id: UUID
    case_number: str
    case_title: Optional[str]
    court_name: Optional[str]
    date_of_order: Optional[date]
    petitioner: Optional[str]
    respondent: Optional[str]
    extraction_status: str
    overall_confidence: Optional[float]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CaseRecordList(BaseModel):
    total: int
    cases: List[CaseRecordResponse]


# Extracted Data Schemas
class ExtractedDataResponse(BaseModel):
    id: UUID
    field_name: str
    field_value: Optional[str]
    confidence_score: float
    source_page: Optional[int]
    page_number: Optional[int]
    char_offset: Optional[int]
    source_text_snippet: Optional[str]
    verification_status: str
    verified_by: Optional[str]
    reviewer_edit: Optional[str]

    class Config:
        from_attributes = True


class ExtractedDataUpdate(BaseModel):
    field_value: Optional[str] = None
    reviewer_edit: Optional[str] = None
    verification_status: Optional[str] = None
    verified_by: Optional[str] = None
    page_number: Optional[int] = None
    char_offset: Optional[int] = None


# Action Plan Schemas
class ActionPlanCreate(BaseModel):
    action_type: str
    action_description: str
    responsible_department: str
    responsible_authority: Optional[str] = None
    priority: str
    deadline_date: Optional[date] = None
    deadline_days: Optional[int] = None
    is_appeal_recommended: bool = False
    appeal_reason: Optional[str] = None
    appeal_court: Optional[str] = None
    ai_confidence: float


class ActionPlanResponse(BaseModel):
    id: UUID
    case_record_id: UUID
    action_type: str
    action_description: str
    responsible_department: str
    responsible_officer: Optional[str]
    responsible_authority: Optional[str]
    priority: str
    deadline_date: Optional[date]
    deadline_days: Optional[int]
    limitation_period: Optional[str]
    appeal_court: Optional[str]
    is_appeal_recommended: bool
    appeal_reason: Optional[str]
    appeal_recommendation: Optional[str]
    appeal_limitation_period: Optional[str]
    compliance_deadline: Optional[str]
    specific_steps: Optional[str]
    ai_confidence: float
    verification_status: str
    verified_by: Optional[str]
    verified_at: Optional[datetime]
    reviewer_notes: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class ActionPlanUpdate(BaseModel):
    action_description: Optional[str] = None
    responsible_department: Optional[str] = None
    responsible_authority: Optional[str] = None
    deadline_date: Optional[date] = None
    priority: Optional[str] = None
    verification_status: Optional[str] = None
    reviewer_notes: Optional[str] = None


# Field Decision for Verification
class FieldDecision(BaseModel):
    field_id: UUID
    decision: str  # approved, edited, rejected
    edited_value: Optional[str] = None
    notes: Optional[str] = None


class VerificationRequest(BaseModel):
    reviewer_name: str
    reviewer_department: str
    field_decisions: List[FieldDecision]
    action_plan_decisions: List[dict] = []
    overall_comments: Optional[str] = None


# Verification Session Schema
class VerificationSessionResponse(BaseModel):
    id: UUID
    case_record_id: UUID
    reviewer_name: str
    reviewer_department: str
    session_start: datetime
    session_end: Optional[datetime]
    total_fields_reviewed: int
    fields_approved: int
    fields_edited: int
    fields_rejected: int
    overall_decision: Optional[str]
    reviewer_comments: Optional[str]

    class Config:
        from_attributes = True


# Dashboard Schemas
class DashboardStats(BaseModel):
    total_cases: int
    pending_extraction: int
    pending_review: int
    approved_cases: int
    critical_actions_due: int
    high_priority_actions: int
    cases_by_department: dict
    recent_cases: List[CaseRecordResponse]
    compliance_rate: float


class DashboardActionItem(BaseModel):
    id: UUID
    case_number: str
    case_title: str
    action_type: str
    action_description: str
    responsible_department: str
    priority: str
    deadline_date: Optional[date]
    days_remaining: Optional[int]
    verification_status: str
    verified_by: Optional[str]

    class Config:
        from_attributes = True
