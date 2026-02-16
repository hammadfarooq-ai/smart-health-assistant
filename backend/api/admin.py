"""Admin: knowledge base and anonymized analytics."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel

from backend.database import get_db
from backend.models.user import User
from backend.models.symptom_history import SymptomHistory
from backend.models.feedback import Feedback
from backend.models.knowledge_base import SymptomSynonym, ConditionSpecialist, SelfCareTemplate, KnowledgeBaseVersion
from backend.api.deps import require_admin

router = APIRouter(prefix="/admin", tags=["admin"])


# --- Analytics (anonymized) ---
@router.get("/analytics/summary")
async def analytics_summary(
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    total_queries = await db.scalar(select(func.count(SymptomHistory.id)))
    total_feedback = await db.scalar(select(func.count(Feedback.id)))
    avg_rating = await db.scalar(select(func.avg(Feedback.rating)).where(Feedback.rating.isnot(None)))
    return {
        "total_symptom_queries": total_queries or 0,
        "total_feedback": total_feedback or 0,
        "average_rating": round(float(avg_rating or 0), 2),
    }


# --- Symptom synonyms ---
class SynonymCreate(BaseModel):
    canonical_symptom: str
    synonym: str
    locale: str = "en"


@router.get("/kb/synonyms")
async def list_synonyms(
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
):
    r = await db.execute(select(SymptomSynonym).offset(skip).limit(limit))
    rows = r.scalars().all()
    return [{"id": x.id, "canonical_symptom": x.canonical_symptom, "synonym": x.synonym, "locale": x.locale} for x in rows]


@router.post("/kb/synonyms")
async def add_synonym(
    data: SynonymCreate,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    s = SymptomSynonym(canonical_symptom=data.canonical_symptom, synonym=data.synonym, locale=data.locale)
    db.add(s)
    await db.commit()
    return {"id": s.id, "ok": True}


# --- Condition -> Specialist ---
class ConditionSpecialistCreate(BaseModel):
    condition: str
    specialist: str
    locale: str = "en"


@router.get("/kb/condition-specialist")
async def list_condition_specialist(
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    r = await db.execute(select(ConditionSpecialist))
    rows = r.scalars().all()
    return [{"id": x.id, "condition": x.condition, "specialist": x.specialist} for x in rows]


@router.post("/kb/condition-specialist")
async def add_condition_specialist(
    data: ConditionSpecialistCreate,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    c = ConditionSpecialist(condition=data.condition, specialist=data.specialist, locale=data.locale)
    db.add(c)
    await db.commit()
    return {"id": c.id, "ok": True}


# --- Self-care templates ---
class SelfCareTemplateCreate(BaseModel):
    condition_or_triage: str
    template_text: str
    locale: str = "en"


@router.get("/kb/self-care")
async def list_self_care(
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    r = await db.execute(select(SelfCareTemplate))
    rows = r.scalars().all()
    return [{"id": x.id, "condition_or_triage": x.condition_or_triage, "template_text": x.template_text} for x in rows]


@router.post("/kb/self-care")
async def add_self_care(
    data: SelfCareTemplateCreate,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    t = SelfCareTemplate(condition_or_triage=data.condition_or_triage, template_text=data.template_text, locale=data.locale)
    db.add(t)
    await db.commit()
    return {"id": t.id, "ok": True}


# --- Version bump ---
@router.post("/kb/version")
async def bump_version(
    comment: str | None = None,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    r = await db.execute(select(func.max(KnowledgeBaseVersion.version)))
    next_v = (r.scalar() or 0) + 1
    v = KnowledgeBaseVersion(version=next_v, comment=comment)
    db.add(v)
    await db.commit()
    return {"version": next_v, "ok": True}
