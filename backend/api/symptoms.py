"""Symptom submission (text) API."""
import uuid
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import get_db
from backend.limiter import limiter
from backend.schemas.symptoms import SymptomInput, SymptomResult
from backend.services.symptom_service import analyze_symptoms
from backend.utils.safety import is_emergency_content, get_emergency_message
from backend.utils.pii import contains_pii
from backend.api.deps import get_current_user_optional
from backend.models.user import User
from backend.models.symptom_history import SymptomHistory

router = APIRouter(prefix="/symptoms", tags=["symptoms"])


@router.post("/analyze", response_model=SymptomResult)
@limiter.limit("30/minute")
async def analyze(
    request: Request,
    data: SymptomInput,
    user: User | None = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db),
):
    if is_emergency_content(data.symptom_text):
        raise HTTPException(
            status_code=400,
            detail=get_emergency_message(),
        )
    if contains_pii(data.symptom_text):
        raise HTTPException(
            status_code=400,
            detail="Please do not include personal information (name, phone, address).",
        )
    if len(data.symptom_text.strip()) < 5:
        raise HTTPException(
            status_code=400,
            detail="Please provide more symptom details (at least 5 characters).",
        )
    result = analyze_symptoms(data)
    if user:
        record = SymptomHistory(
            id=uuid.uuid4().hex,
            user_id=user.id,
            symptom_text=data.symptom_text[:2000],
            age=data.age,
            sex=data.sex,
            duration_days=data.duration_days,
            severity=data.severity,
            risk_flags=data.risk_flags,
            source="text",
            top_conditions=[{"condition": c.condition, "confidence": c.confidence} for c in result.top_conditions],
            triage_level=result.triage_level,
            specialist=result.specialist,
            guidance_bullets=result.guidance_bullets,
            red_flags=result.red_flags,
            explanation=result.explanation,
        )
        db.add(record)
        await db.commit()
    return result
