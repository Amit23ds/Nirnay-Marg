from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database.connection import get_db
from database.models import CaseRecord, ExtractedData
from schemas.pydantic_models import ExtractedDataResponse

router = APIRouter(prefix="/api/extraction", tags=["extraction"])


@router.get("/{case_record_id}")
async def get_extracted_data(case_record_id: str, db: AsyncSession = Depends(get_db)):
    """Get all extracted data for a case"""
    try:
        result = await db.execute(
            select(ExtractedData).where(
                ExtractedData.case_record_id == case_record_id
            )
        )
        extracted_fields = result.scalars().all()
        
        if not extracted_fields:
            raise HTTPException(status_code=404, detail="No extracted data found")
        
        # Get case record for context
        case_result = await db.execute(
            select(CaseRecord).where(CaseRecord.id == case_record_id)
        )
        case_record = case_result.scalar_one_or_none()
        
        return {
            "case_record": {
                "id": str(case_record.id),
                "case_number": case_record.case_number,
                "case_title": case_record.case_title,
                "court_name": case_record.court_name,
                "overall_confidence": case_record.overall_confidence
            },
            "extracted_fields": [
                {
                    "id": str(field.id),
                    "field_name": field.field_name,
                    "field_value": field.field_value,
                    "confidence_score": field.confidence_score,
                    "source_snippet": field.source_text_snippet[:200] if field.source_text_snippet else None,
                    "verification_status": field.verification_status
                }
                for field in extracted_fields
            ]
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{case_record_id}/pdf-highlight")
async def get_pdf_highlights(case_record_id: str, db: AsyncSession = Depends(get_db)):
    """Get page numbers and text snippets for PDF highlighting"""
    try:
        result = await db.execute(
            select(ExtractedData).where(
                ExtractedData.case_record_id == case_record_id
            )
        )
        extracted_fields = result.scalars().all()
        
        highlights = []
        for field in extracted_fields:
            if field.source_text_snippet and field.source_page:
                highlights.append({
                    "page": field.source_page,
                    "field_name": field.field_name,
                    "snippet": field.source_text_snippet[:100],
                    "confidence": field.confidence_score
                })
        
        return {"highlights": highlights}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{case_record_id}/field/{field_id}")
async def update_extracted_field(
    case_record_id: str,
    field_id: str,
    field_update: dict,
    db: AsyncSession = Depends(get_db)
):
    """Update a single extracted field"""
    try:
        result = await db.execute(
            select(ExtractedData).where(ExtractedData.id == field_id)
        )
        field = result.scalar_one_or_none()
        
        if not field:
            raise HTTPException(status_code=404, detail="Field not found")
        
        # Update field
        if "field_value" in field_update:
            field.field_value = field_update["field_value"]
        if "verification_status" in field_update:
            field.verification_status = field_update["verification_status"]
        
        await db.commit()
        
        return {"status": "updated", "field_id": str(field.id)}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
