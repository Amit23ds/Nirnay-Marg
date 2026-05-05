from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime
from typing import List

from database.connection import get_db
from database.models import (
    CaseRecord, ExtractedData, ActionPlan, VerificationSession, AuditLog
)
from schemas.pydantic_models import VerificationRequest

router = APIRouter(prefix="/api/verification", tags=["verification"])


@router.get("/pending")
async def get_pending_cases(db: AsyncSession = Depends(get_db)):
    """Get cases pending verification"""
    try:
        result = await db.execute(
            select(CaseRecord).where(
                CaseRecord.extraction_status == "extracted"
            )
        )
        cases = result.scalars().all()
        
        return {
            "total": len(cases),
            "cases": [
                {
                    "id": str(case.id),
                    "case_number": case.case_number,
                    "case_title": case.case_title,
                    "court_name": case.court_name,
                    "overall_confidence": case.overall_confidence,
                    "created_at": case.created_at.isoformat()
                }
                for case in cases
            ]
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{case_record_id}")
async def get_verification_package(case_record_id: str, db: AsyncSession = Depends(get_db)):
    """Get complete verification package"""
    try:
        # Get case record
        case_result = await db.execute(
            select(CaseRecord).where(CaseRecord.id == case_record_id)
        )
        case_record = case_result.scalar_one_or_none()
        
        if not case_record:
            raise HTTPException(status_code=404, detail="Case not found")
        
        # Get extracted fields
        fields_result = await db.execute(
            select(ExtractedData).where(
                ExtractedData.case_record_id == case_record_id
            )
        )
        extracted_fields = fields_result.scalars().all()
        
        # Get action plans
        plans_result = await db.execute(
            select(ActionPlan).where(
                ActionPlan.case_record_id == case_record_id
            )
        )
        action_plans = plans_result.scalars().all()
        
        return {
            "case_record": {
                "id": str(case_record.id),
                "case_number": case_record.case_number,
                "case_title": case_record.case_title,
                "court_name": case_record.court_name,
                "date_of_order": str(case_record.date_of_order) if case_record.date_of_order else None,
                "overall_confidence": case_record.overall_confidence,
                "extraction_status": case_record.extraction_status,
                "pdf_file_name": case_record.pdf_file_name
            },
            "extracted_fields": [
                {
                    "id": str(field.id),
                    "field_name": field.field_name,
                    "field_value": field.field_value,
                    "confidence_score": field.confidence_score,
                    "source_snippet": field.source_text_snippet[:300] if field.source_text_snippet else None,
                    "verification_status": field.verification_status,
                    "verified_by": field.verified_by
                }
                for field in extracted_fields
            ],
            "action_plans": [
                {
                    "id": str(plan.id),
                    "action_type": plan.action_type,
                    "action_description": plan.action_description,
                    "responsible_department": plan.responsible_department,
                    "priority": plan.priority,
                    "deadline_date": str(plan.deadline_date) if plan.deadline_date else None,
                    "is_appeal_recommended": plan.is_appeal_recommended,
                    "ai_confidence": plan.ai_confidence,
                    "verification_status": plan.verification_status,
                    "specific_steps": plan.specific_steps
                }
                for plan in action_plans
            ],
            "pdf_url": f"/uploads/{case_record.pdf_file_name}"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{case_record_id}/submit")
async def submit_verification(
    case_record_id: str,
    verification_request: dict,
    db: AsyncSession = Depends(get_db)
):
    """Submit verification decisions"""
    try:
        reviewer_name = verification_request.get("reviewer_name", "System")
        reviewer_department = verification_request.get("reviewer_department", "")
        field_decisions = verification_request.get("field_decisions", [])
        action_plan_decisions = verification_request.get("action_plan_decisions", [])
        
        # Create verification session
        session = VerificationSession(
            case_record_id=case_record_id,
            reviewer_name=reviewer_name,
            reviewer_department=reviewer_department,
            session_start=datetime.utcnow(),
            total_fields_reviewed=len(field_decisions) + len(action_plan_decisions),
            overall_decision="pending"
        )
        db.add(session)
        
        # Process field decisions
        for decision in field_decisions:
            field_id = decision.get("field_id")
            decision_type = decision.get("decision")
            edited_value = decision.get("edited_value")
            notes = decision.get("notes")
            
            field_result = await db.execute(
                select(ExtractedData).where(ExtractedData.id == field_id)
            )
            field = field_result.scalar_one_or_none()
            
            if field:
                if decision_type == "approved":
                    field.verification_status = "approved"
                    session.fields_approved += 1
                elif decision_type == "edited":
                    field.verification_status = "edited"
                    field.reviewer_edit = edited_value
                    session.fields_edited += 1
                elif decision_type == "rejected":
                    field.verification_status = "rejected"
                    session.fields_rejected += 1
                
                field.verified_by = reviewer_name
                field.verified_at = datetime.utcnow()
        
        # Process action plan decisions
        for decision in action_plan_decisions:
            plan_id = decision.get("plan_id")
            decision_type = decision.get("decision")
            notes = decision.get("notes")
            
            plan_result = await db.execute(
                select(ActionPlan).where(ActionPlan.id == plan_id)
            )
            plan = plan_result.scalar_one_or_none()
            
            if plan:
                if decision_type == "approved":
                    plan.verification_status = "approved"
                    session.fields_approved += 1
                elif decision_type == "edited":
                    plan.verification_status = "edited"
                    session.fields_edited += 1
                elif decision_type == "rejected":
                    plan.verification_status = "rejected"
                    session.fields_rejected += 1
                
                plan.verified_by = reviewer_name
                plan.verified_at = datetime.utcnow()
                plan.reviewer_notes = notes
        
        # Determine overall decision
        if session.fields_rejected == 0 and session.fields_edited == 0:
            session.overall_decision = "approved"
        elif session.fields_rejected == 0:
            session.overall_decision = "approved_with_edits"
        else:
            session.overall_decision = "rejected"
        
        session.session_end = datetime.utcnow()
        
        # Update case record status
        case_result = await db.execute(
            select(CaseRecord).where(CaseRecord.id == case_record_id)
        )
        case_record = case_result.scalar_one()
        case_record.extraction_status = "verified"
        
        # Create audit log
        audit_log = AuditLog(
            case_record_id=case_record_id,
            action="Verification Submitted",
            performed_by=reviewer_name,
            timestamp=datetime.utcnow(),
            new_value=session.overall_decision
        )
        db.add(audit_log)
        
        await db.commit()
        
        return {
            "status": "submitted",
            "verification_id": str(session.id),
            "overall_decision": session.overall_decision,
            "summary": {
                "total_reviewed": session.total_fields_reviewed,
                "approved": session.fields_approved,
                "edited": session.fields_edited,
                "rejected": session.fields_rejected
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{case_record_id}/action-plan/{plan_id}")
async def verify_action_plan(
    case_record_id: str,
    plan_id: str,
    decision_data: dict,
    db: AsyncSession = Depends(get_db)
):
    """Approve/Edit/Reject individual action plan"""
    try:
        result = await db.execute(
            select(ActionPlan).where(ActionPlan.id == plan_id)
        )
        plan = result.scalar_one_or_none()
        
        if not plan:
            raise HTTPException(status_code=404, detail="Action plan not found")
        
        decision = decision_data.get("decision")
        plan.verification_status = decision
        plan.verified_by = decision_data.get("reviewed_by", "System")
        plan.verified_at = datetime.utcnow()
        plan.reviewer_notes = decision_data.get("reviewer_notes")
        
        await db.commit()
        
        return {
            "status": "updated",
            "plan_id": str(plan.id),
            "verification_status": plan.verification_status
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
