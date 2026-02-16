"""Feedback API: store rating and optional comment."""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db
from backend.models.user import User
from backend.models.feedback import Feedback
from backend.schemas.feedback import FeedbackCreate
from backend.api.deps import get_current_user_optional
import uuid

router = APIRouter(prefix="/feedback", tags=["feedback"])


@router.post("")
async def submit_feedback(
    data: FeedbackCreate,
    user: User | None = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db),
):
    fid = uuid.uuid4().hex
    fb = Feedback(
        id=fid,
        user_id=user.id if user else None,
        history_id=data.history_id,
        rating=data.rating,
        comment=data.comment,
    )
    db.add(fb)
    await db.commit()
    return {"id": fid, "ok": True}
