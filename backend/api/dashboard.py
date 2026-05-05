from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime, timedelta

from database.connection import get_db
from database.models import CaseRecord, ActionPlan, ExtractedData, VerificationSession

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/stats")
async def get_dashboard_stats(db: AsyncSession = Depends(get_db)):
    """Get dashboard statistics"""
    try:
        # Total cases
        total_result = await db.execute(select(func.count(CaseRecord.id)))
        total_cases = total_result.scalar() or 0
        
        # Pending extraction
        pending_result = await db.execute(
            select(func.count(CaseRecord.id)).where(
                CaseRecord.extraction_status == "pending"
            )
        )
        pending_extraction = pending_result.scalar() or 0
        
        # Pending review
        extracted_result = await db.execute(
            select(func.count(CaseRecord.id)).where(
                CaseRecord.extraction_status == "extracted"
            )
        )
        pending_review = extracted_result.scalar() or 0
        
        # Approved cases
        approved_result = await db.execute(
            select(func.count(CaseRecord.id)).where(
                CaseRecord.extraction_status == "verified"
            )
        )
        approved_cases = approved_result.scalar() or 0
        
        # Critical actions due
        today = datetime.utcnow().date()
        week_later = today + timedelta(days=7)
        
        critical_result = await db.execute(
            select(func.count(ActionPlan.id)).where(
                ActionPlan.deadline_date.isnot(None),
                ActionPlan.deadline_date <= week_later,
                ActionPlan.verification_status == "approved",
                ActionPlan.priority.in_(["critical", "high"])
            )
        )
        critical_actions = critical_result.scalar() or 0
        
        # High priority actions
        high_result = await db.execute(
            select(func.count(ActionPlan.id)).where(
                ActionPlan.priority == "high",
                ActionPlan.verification_status == "approved"
            )
        )
        high_priority = high_result.scalar() or 0
        
        # Recent cases
        recent_result = await db.execute(
            select(CaseRecord).order_by(CaseRecord.created_at.desc()).limit(5)
        )
        recent_cases = recent_result.scalars().all()
        
        return {
            "total_cases": total_cases,
            "pending_extraction": pending_extraction,
            "pending_review": pending_review,
            "approved_cases": approved_cases,
            "critical_actions_due": critical_actions,
            "high_priority_actions": high_priority,
            "recent_cases": [
                {
                    "id": str(case.id),
                    "case_number": case.case_number,
                    "case_title": case.case_title,
                    "court_name": case.court_name,
                    "created_at": case.created_at.isoformat()
                }
                for case in recent_cases
            ],
            "compliance_rate": round((approved_cases / total_cases * 100) if total_cases > 0 else 0, 2)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/action-plans")
async def get_action_plans(
    department: str = None,
    priority: str = None,
    status: str = "approved",
    db: AsyncSession = Depends(get_db)
):
    """Get approved action plans with filters"""
    try:
        query = select(ActionPlan).where(
            ActionPlan.verification_status == status
        )
        
        if department:
            query = query.where(ActionPlan.responsible_department.contains(department))
        
        if priority:
            query = query.where(ActionPlan.priority == priority)
        
        # Order by deadline
        query = query.order_by(ActionPlan.deadline_date.asc())
        
        result = await db.execute(query)
        action_plans = result.scalars().all()
        
        today = datetime.utcnow().date()
        
        return {
            "total": len(action_plans),
            "action_plans": [
                {
                    "id": str(plan.id),
                    "case_record_id": str(plan.case_record_id),
                    "action_type": plan.action_type,
                    "action_description": plan.action_description[:100],
                    "responsible_department": plan.responsible_department,
                    "priority": plan.priority,
                    "deadline_date": str(plan.deadline_date) if plan.deadline_date else None,
                    "days_remaining": (plan.deadline_date - today).days if plan.deadline_date else None,
                    "verification_status": plan.verification_status,
                    "verified_by": plan.verified_by,
                    "is_overdue": plan.deadline_date < today if plan.deadline_date else False
                }
                for plan in action_plans
            ]
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/department/{department_name}")
async def get_department_view(department_name: str, db: AsyncSession = Depends(get_db)):
    """Get department-specific action plans"""
    try:
        result = await db.execute(
            select(ActionPlan).where(
                ActionPlan.responsible_department.contains(department_name),
                ActionPlan.verification_status == "approved"
            ).order_by(ActionPlan.deadline_date.asc())
        )
        action_plans = result.scalars().all()
        
        today = datetime.utcnow().date()
        
        return {
            "department": department_name,
            "total_actions": len(action_plans),
            "critical_count": sum(1 for p in action_plans if p.priority == "critical"),
            "action_plans": [
                {
                    "id": str(plan.id),
                    "action_description": plan.action_description,
                    "priority": plan.priority,
                    "deadline_date": str(plan.deadline_date) if plan.deadline_date else None,
                    "days_remaining": (plan.deadline_date - today).days if plan.deadline_date else None,
                    "specific_steps": plan.specific_steps
                }
                for plan in action_plans
            ]
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/cases")
async def get_cases(status: str = None, db: AsyncSession = Depends(get_db)):
    """Get all cases with their verification status"""
    try:
        query = select(CaseRecord)
        
        if status:
            query = query.where(CaseRecord.extraction_status == status)
        
        query = query.order_by(CaseRecord.created_at.desc())
        
        result = await db.execute(query)
        cases = result.scalars().all()
        
        return {
            "total": len(cases),
            "cases": [
                {
                    "id": str(case.id),
                    "case_number": case.case_number,
                    "case_title": case.case_title,
                    "court_name": case.court_name,
                    "date_of_order": str(case.date_of_order) if case.date_of_order else None,
                    "overall_confidence": case.overall_confidence,
                    "extraction_status": case.extraction_status,
                    "created_at": case.created_at.isoformat()
                }
                for case in cases
            ]
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/export/{case_record_id}")
async def export_case(case_record_id: str, db: AsyncSession = Depends(get_db)):
    """Export action plans as structured data"""
    try:
        # Get case record
        case_result = await db.execute(
            select(CaseRecord).where(CaseRecord.id == case_record_id)
        )
        case_record = case_result.scalar_one_or_none()
        
        if not case_record:
            raise HTTPException(status_code=404, detail="Case not found")
        
        # Get action plans
        plans_result = await db.execute(
            select(ActionPlan).where(ActionPlan.case_record_id == case_record_id)
        )
        action_plans = plans_result.scalars().all()
        
        export_data = {
            "case": {
                "case_number": case_record.case_number,
                "case_title": case_record.case_title,
                "court_name": case_record.court_name,
                "date_of_order": str(case_record.date_of_order) if case_record.date_of_order else None,
                "petitioner": case_record.petitioner,
                "respondent": case_record.respondent
            },
            "action_plans": [
                {
                    "action_type": plan.action_type,
                    "action_description": plan.action_description,
                    "responsible_department": plan.responsible_department,
                    "priority": plan.priority,
                    "deadline_date": str(plan.deadline_date) if plan.deadline_date else None,
                    "specific_steps": plan.specific_steps,
                    "verification_status": plan.verification_status,
                    "verified_by": plan.verified_by
                }
                for plan in action_plans
            ]
        }
        
        return export_data
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
