"""History and PDF export for registered users."""
import os
import uuid
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse

from backend.database import get_db
from backend.models.user import User
from backend.models.symptom_history import SymptomHistory
from backend.schemas.symptoms import SymptomHistoryItem, ConditionPrediction, ExportRequest
from backend.api.deps import get_current_user
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

router = APIRouter(prefix="/history", tags=["history"])


@router.get("", response_model=list[SymptomHistoryItem])
async def list_history(
    limit: int = 50,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(SymptomHistory)
        .where(SymptomHistory.user_id == user.id)
        .order_by(desc(SymptomHistory.created_at))
        .limit(limit)
    )
    rows = result.scalars().all()
    return [
        SymptomHistoryItem(
            id=r.id,
            symptom_text=r.symptom_text,
            top_conditions=[ConditionPrediction(condition=c["condition"], confidence=c["confidence"]) for c in (r.top_conditions or [])],
            triage_level=r.triage_level,
            specialist=r.specialist,
            created_at=r.created_at.isoformat() if r.created_at else "",
        )
        for r in rows
    ]


@router.delete("/{history_id}")
async def delete_history(
    history_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(SymptomHistory).where(SymptomHistory.id == history_id, SymptomHistory.user_id == user.id)
    )
    row = result.scalar_one_or_none()
    if not row:
        raise HTTPException(status_code=404, detail="History entry not found")
    await db.delete(row)
    await db.commit()
    return {"ok": True}


def _build_pdf(entries: list[SymptomHistory], out_path: str):
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import inch

    c = canvas.Canvas(out_path, pagesize=letter)
    width, height = letter
    y = height - inch
    disclaimer = (
        "This report is for informational purposes only and is not a medical diagnosis. "
        "Consult qualified healthcare professionals for clinical decisions."
    )
    c.setFont("Helvetica-Bold", 14)
    c.drawString(inch, y, "Symptom History Export")
    y -= 0.3 * inch
    c.setFont("Helvetica", 9)
    c.drawString(inch, y, f"Generated: {datetime.utcnow().isoformat()}Z")
    y -= 0.2 * inch
    c.setFont("Helvetica-Oblique", 8)
    c.drawString(inch, y, disclaimer)
    y -= 0.5 * inch

    for entry in entries:
        if y < inch * 2:
            c.showPage()
            y = height - inch
        c.setFont("Helvetica-Bold", 10)
        c.drawString(inch, y, entry.symptom_text[:80] + ("..." if len(entry.symptom_text) > 80 else ""))
        y -= 0.25 * inch
        c.setFont("Helvetica", 9)
        c.drawString(inch, y, f"Triage: {entry.triage_level} | Specialist: {entry.specialist or 'N/A'}")
        y -= 0.2 * inch
        for cond in (entry.top_conditions or [])[:3]:
            if isinstance(cond, dict):
                c.drawString(inch + 0.2 * inch, y, f"- {cond.get('condition', '')} ({cond.get('confidence', 0):.2f})")
            y -= 0.2 * inch
        y -= 0.3 * inch
    c.save()


@router.post("/export")
async def export_pdf(
    body: ExportRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not body.history_ids:
        raise HTTPException(status_code=400, detail="Provide at least one history id.")
    result = await db.execute(
        select(SymptomHistory).where(
            SymptomHistory.id.in_(body.history_ids),
            SymptomHistory.user_id == user.id,
        )
    )
    entries = list(result.scalars().all())
    if not entries:
        raise HTTPException(status_code=404, detail="No matching history entries.")
    export_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "exports")
    os.makedirs(export_dir, exist_ok=True)
    filename = f"health_export_{user.id[:8]}_{uuid.uuid4().hex[:8]}.pdf"
    out_path = os.path.join(export_dir, filename)
    _build_pdf(entries, out_path)
    return FileResponse(out_path, filename=filename, media_type="application/pdf")
