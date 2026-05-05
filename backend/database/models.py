from sqlalchemy import Column, String, Text, Float, Date, DateTime, Boolean, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from .connection import Base


class CaseRecord(Base):
    __tablename__ = "case_records"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    case_number = Column(String(100), nullable=False, index=True)
    case_title = Column(String(500))
    court_name = Column(String(200))
    date_of_order = Column(Date, nullable=True)
    petitioner = Column(String(500))
    respondent = Column(String(500))
    pdf_file_path = Column(String(500))
    pdf_file_name = Column(String(200))
    raw_extracted_text = Column(Text)
    extraction_status = Column(String(50), default="pending")  # pending, processing, extracted, failed
    overall_confidence = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    extracted_data = relationship("ExtractedData", back_populates="case_record", cascade="all, delete-orphan")
    action_plans = relationship("ActionPlan", back_populates="case_record", cascade="all, delete-orphan")
    verification_sessions = relationship("VerificationSession", back_populates="case_record", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="case_record", cascade="all, delete-orphan")


class ExtractedData(Base):
    __tablename__ = "extracted_data"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    case_record_id = Column(UUID(as_uuid=True), ForeignKey("case_records.id", ondelete="CASCADE"), nullable=False)
    field_name = Column(String(100))
    field_value = Column(Text)
    confidence_score = Column(Float)
    source_page = Column(Integer, nullable=True)
    source_text_snippet = Column(Text)
    is_verified = Column(Boolean, default=False)
    verified_by = Column(String(100), nullable=True)
    verified_at = Column(DateTime, nullable=True)
    reviewer_edit = Column(Text, nullable=True)
    verification_status = Column(String(20), default="pending")  # pending, approved, edited, rejected
    created_at = Column(DateTime, default=datetime.utcnow)

    case_record = relationship("CaseRecord", back_populates="extracted_data")


class ActionPlan(Base):
    __tablename__ = "action_plans"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    case_record_id = Column(UUID(as_uuid=True), ForeignKey("case_records.id", ondelete="CASCADE"), nullable=False)
    action_type = Column(String(100))  # comply_with_order, file_appeal, seek_clarification, etc
    action_description = Column(Text)
    responsible_department = Column(String(200))
    responsible_officer = Column(String(200), nullable=True)
    priority = Column(String(20))  # critical, high, medium, low
    deadline_date = Column(Date, nullable=True)
    deadline_days = Column(Integer, nullable=True)
    limitation_period = Column(String(200), nullable=True)
    appeal_court = Column(String(200), nullable=True)
    is_appeal_recommended = Column(Boolean, default=False)
    appeal_reason = Column(Text, nullable=True)
    specific_steps = Column(Text, nullable=True)
    ai_confidence = Column(Float)
    verification_status = Column(String(20), default="pending")  # pending, approved, edited, rejected
    verified_by = Column(String(100), nullable=True)
    verified_at = Column(DateTime, nullable=True)
    reviewer_notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    case_record = relationship("CaseRecord", back_populates="action_plans")


class VerificationSession(Base):
    __tablename__ = "verification_sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    case_record_id = Column(UUID(as_uuid=True), ForeignKey("case_records.id", ondelete="CASCADE"), nullable=False)
    reviewer_name = Column(String(100))
    reviewer_department = Column(String(200))
    session_start = Column(DateTime, default=datetime.utcnow)
    session_end = Column(DateTime, nullable=True)
    total_fields_reviewed = Column(Integer, default=0)
    fields_approved = Column(Integer, default=0)
    fields_edited = Column(Integer, default=0)
    fields_rejected = Column(Integer, default=0)
    overall_decision = Column(String(20), nullable=True)  # approved, approved_with_edits, rejected, pending
    reviewer_comments = Column(Text, nullable=True)

    case_record = relationship("CaseRecord", back_populates="verification_sessions")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    case_record_id = Column(UUID(as_uuid=True), ForeignKey("case_records.id", ondelete="CASCADE"), nullable=False)
    action = Column(String(200))
    performed_by = Column(String(100))
    timestamp = Column(DateTime, default=datetime.utcnow)
    old_value = Column(Text, nullable=True)
    new_value = Column(Text, nullable=True)
    ip_address = Column(String(50), nullable=True)

    case_record = relationship("CaseRecord", back_populates="audit_logs")
