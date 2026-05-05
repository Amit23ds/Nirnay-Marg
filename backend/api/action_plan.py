from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime

from database.connection import get_db
from database.models import ActionPlan, CaseRecord

router = APIRouter(prefix="/api/action-plan", tags=["action_plan"])


@router.get("/{case_record_id}")
async def get_action_plans(case_record_id: str, db: AsyncSession = Depends(get_db)):
    """Get all action plans for a case"""
    try:
        result = await db.execute(
            select(ActionPlan).where(ActionPlan.case_record_id == case_record_id)
        )
        action_plans = result.scalars().all()
        
        return {
            "case_record_id": case_record_id,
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
            ]
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{case_record_id}/{plan_id}")
async def get_action_plan(
    case_record_id: str,
    plan_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific action plan"""
    try:
        result = await db.execute(
            select(ActionPlan).where(ActionPlan.id == plan_id)
        )
        plan = result.scalar_one_or_none()
        
        if not plan:
            raise HTTPException(status_code=404, detail="Action plan not found")
        
        return {
            "id": str(plan.id),
            "case_record_id": str(plan.case_record_id),
            "action_type": plan.action_type,
            "action_description": plan.action_description,
            "responsible_department": plan.responsible_department,
            "responsible_officer": plan.responsible_officer,
            "priority": plan.priority,
            "deadline_date": str(plan.deadline_date) if plan.deadline_date else None,
            "deadline_days": plan.deadline_days,
            "appeal_court": plan.appeal_court,
            "is_appeal_recommended": plan.is_appeal_recommended,
            "appeal_reason": plan.appeal_reason,
            "specific_steps": plan.specific_steps,
            "ai_confidence": plan.ai_confidence,
            "verification_status": plan.verification_status,
            "verified_by": plan.verified_by,
            "reviewer_notes": plan.reviewer_notes
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{case_record_id}/{plan_id}")
async def update_action_plan(
    case_record_id: str,
    plan_id: str,
    plan_update: dict,
    db: AsyncSession = Depends(get_db)
):
    """Update an action plan"""
    try:
        result = await db.execute(
            select(ActionPlan).where(ActionPlan.id == plan_id)
        )
        plan = result.scalar_one_or_none()
        
        if not plan:
            raise HTTPException(status_code=404, detail="Action plan not found")
        
        # Update fields
        for key, value in plan_update.items():
            if hasattr(plan, key) and key not in ["id", "case_record_id", "created_at"]:
                setattr(plan, key, value)
        
        plan.updated_at = datetime.utcnow()
        await db.commit()
        
        return {"status": "updated", "plan_id": str(plan.id)}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
