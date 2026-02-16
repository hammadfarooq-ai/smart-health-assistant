"""Symptom query history and results."""
from sqlalchemy import Column, String, Text, DateTime, Integer, Float, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.database import Base


class SymptomHistory(Base):
    __tablename__ = "symptom_history"

    id = Column(String(64), primary_key=True, index=True)
    user_id = Column(String(64), ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    # Input
    symptom_text = Column(Text, nullable=False)
    age = Column(Integer, nullable=True)
    sex = Column(String(20), nullable=True)
    duration_days = Column(Integer, nullable=True)
    severity = Column(Integer, nullable=True)  # 1-5
    risk_flags = Column(JSON, nullable=True)  # e.g. ["pregnancy", "chronic_disease"]
    source = Column(String(20), default="text")  # text | voice
    # Output (stored for history/export)
    top_conditions = Column(JSON, nullable=False)  # [{condition, confidence}, ...]
    triage_level = Column(String(30), nullable=False)  # self_care | see_gp | urgent_care
    specialist = Column(String(100), nullable=True)
    guidance_bullets = Column(JSON, nullable=True)
    red_flags = Column(JSON, nullable=True)
    explanation = Column(JSON, nullable=True)  # SHAP/LIME data
    # Meta
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="history")
