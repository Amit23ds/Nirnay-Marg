from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import select
import os
import uuid
from pathlib import Path
from datetime import datetime
import shutil

from database.connection import get_db
from database.models import CaseRecord, ExtractedData, ActionPlan, AuditLog
from schemas.pydantic_models import CaseRecordResponse
from services.pdf_parser import PDFParserService
from services.ai_extractor import AIExtractorService
from services.action_plan_generator import ActionPlanGeneratorService
from services.confidence_scorer import ConfidenceScorerService

router = APIRouter(prefix="/api/upload", tags=["upload"])

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploads")
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", 52428800))

# Ensure upload directory exists
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/judgment")
async def upload_judgment(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """Upload court judgment PDF file"""
    
    # Validate file
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    if file.size > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File size exceeds maximum limit of 50MB")
    
    try:
        # Save file
        file_id = str(uuid.uuid4())
        file_path = os.path.join(UPLOAD_DIR, f"{file_id}.pdf")
        
        with open(file_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
        
        # Create case record
        case_record = CaseRecord(
            case_number=f"TEMP-{file_id[:8]}",
            case_title=file.filename.replace(".pdf", ""),
            pdf_file_path=file_path,
            pdf_file_name=file.filename,
            extraction_status="pending",
            raw_extracted_text=""
        )
        
        db.add(case_record)
        await db.flush()
        
        # Create audit log
        audit_log = AuditLog(
            case_record_id=case_record.id,
            action="PDF Uploaded",
            performed_by="System",
            timestamp=datetime.utcnow()
        )
        db.add(audit_log)
        
        await db.commit()
        
        # Start background processing
        background_tasks.add_task(
            process_judgment,
            case_record_id=case_record.id,
            file_path=file_path
        )
        
        return {
            "case_record_id": str(case_record.id),
            "status": "processing",
            "message": "File uploaded successfully. Processing started."
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


async def process_judgment(case_record_id: str, file_path: str):
    """Background task: Process uploaded judgment"""
    from database.connection import async_session
    
    pdf_parser = PDFParserService()
    ai_extractor = AIExtractorService()
    confidence_scorer = ConfidenceScorerService()
    action_plan_generator = ActionPlanGeneratorService()
    
    async with async_session() as db:
        try:
            # Update status
            result = await db.execute(
                select(CaseRecord).where(CaseRecord.id == case_record_id)
            )
            case_record = result.scalar_one()
            case_record.extraction_status = "processing"
            await db.commit()
            
            # Parse PDF
            pdf_data = await pdf_parser.parse_pdf(file_path)
            case_record.raw_extracted_text = pdf_data["text"]
            await db.commit()
            
            # Extract information
            extracted_info = await ai_extractor.extract_case_information(
                pdf_data["text"],
                case_record.pdf_file_name
            )
            
            # Update case record with extracted info
            case_record.case_number = extracted_info.get("case_number", case_record.case_number)
            case_record.case_title = extracted_info.get("case_title")
            case_record.court_name = extracted_info.get("court_name")
            
            # Parse date
            if extracted_info.get("date_of_order"):
                try:
                    from datetime import datetime
                    date_obj = datetime.strptime(
                        extracted_info["date_of_order"],
                        "%Y-%m-%d"
                    ).date()
                    case_record.date_of_order = date_obj
                except:
                    pass
            
            case_record.petitioner = extracted_info.get("petitioner")
            case_record.respondent = extracted_info.get("respondent")
            
            await db.commit()
            
            # Calculate confidence scores
            confidence_scores = await ai_extractor.calculate_confidence(
                extracted_info,
                pdf_data["text"]
            )
            
            # Save extracted fields
            field_mapping = {
                "case_number": extracted_info.get("case_number"),
                "case_title": extracted_info.get("case_title"),
                "court_name": extracted_info.get("court_name"),
                "date_of_order": extracted_info.get("date_of_order"),
                "petitioner": extracted_info.get("petitioner"),
                "respondent": extracted_info.get("respondent"),
                "subject_matter": extracted_info.get("subject_matter"),
                "key_directions": extracted_info.get("key_directions"),
                "timelines": extracted_info.get("timelines"),
                "appeal_information": extracted_info.get("appeal_information"),
                "penalty_details": extracted_info.get("penalty_or_compensation"),
                "government_department": extracted_info.get("government_department_involved")
            }
            
            for field_name, field_value in field_mapping.items():
                if field_value:
                    confidence = confidence_scores.get(field_name, 0.7)
                    
                    extracted_data = ExtractedData(
                        case_record_id=case_record.id,
                        field_name=field_name,
                        field_value=str(field_value)[:1000],
                        confidence_score=confidence,
                        source_text_snippet=str(field_value)[:500],
                        verification_status="pending"
                    )
                    db.add(extracted_data)
            
            # Calculate overall confidence
            overall_confidence = confidence_scorer.get_overall_confidence(confidence_scores)
            case_record.overall_confidence = overall_confidence
            
            await db.commit()
            
            # Generate action plans
            action_plans = await action_plan_generator.generate_action_plan(
                extracted_info,
                case_record_id
            )
            
            for plan_data in action_plans:
                action_plan = ActionPlan(
                    case_record_id=case_record.id,
                    action_type=plan_data.get("action_type"),
                    action_description=plan_data.get("action_description"),
                    responsible_department=plan_data.get("responsible_department"),
                    priority=plan_data.get("priority"),
                    deadline_days=plan_data.get("deadline_days"),
                    is_appeal_recommended=plan_data.get("is_appeal_recommended", False),
                    appeal_court=plan_data.get("appeal_court"),
                    specific_steps=plan_data.get("specific_steps"),
                    ai_confidence=plan_data.get("ai_confidence", 0.8),
                    verification_status="pending"
                )
                
                # Parse deadline date
                if plan_data.get("deadline_date"):
                    try:
                        deadline = datetime.strptime(
                            plan_data["deadline_date"],
                            "%Y-%m-%d"
                        ).date()
                        action_plan.deadline_date = deadline
                    except:
                        pass
                
                db.add(action_plan)
            
            # Update status to extracted
            case_record.extraction_status = "extracted"
            await db.commit()
            
            # Create audit log
            audit_log = AuditLog(
                case_record_id=case_record.id,
                action="Extraction Completed",
                performed_by="System",
                timestamp=datetime.utcnow()
            )
            db.add(audit_log)
            await db.commit()
        
        except Exception as e:
            print(f"Processing error: {str(e)}")
            # Update status to failed
            result = await db.execute(
                select(CaseRecord).where(CaseRecord.id == case_record_id)
            )
            case_record = result.scalar_one()
            case_record.extraction_status = "failed"
            await db.commit()


@router.get("/status/{case_record_id}")
async def upload_status(case_record_id: str, db: AsyncSession = Depends(get_db)):
    """Get upload and processing status"""
    try:
        result = await db.execute(
            select(CaseRecord).where(CaseRecord.id == case_record_id)
        )
        case_record = result.scalar_one_or_none()
        
        if not case_record:
            raise HTTPException(status_code=404, detail="Case record not found")
        
        progress_mapping = {
            "pending": 10,
            "processing": 50,
            "extracted": 100,
            "failed": 0
        }
        
        return {
            "status": case_record.extraction_status,
            "progress": progress_mapping.get(case_record.extraction_status, 0),
            "case_record_id": str(case_record.id),
            "case_number": case_record.case_number
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
