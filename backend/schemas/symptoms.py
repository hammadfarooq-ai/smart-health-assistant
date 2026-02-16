"""Symptom submission and result schemas."""
from pydantic import BaseModel, Field
from typing import Optional


class SymptomInput(BaseModel):
    symptom_text: str = Field(..., min_length=5, max_length=500)
    age: Optional[int] = Field(None, ge=0, le=120)
    sex: Optional[str] = None
    duration_days: Optional[int] = Field(None, ge=0, le=3650)
    severity: Optional[int] = Field(None, ge=1, le=5)
    risk_flags: Optional[list[str]] = None  # e.g. pregnancy, chronic_disease


class ConditionPrediction(BaseModel):
    condition: str
    confidence: float = Field(..., ge=0, le=1)


class SymptomResult(BaseModel):
    top_conditions: list[ConditionPrediction]
    triage_level: str  # self_care | see_gp | urgent_care
    specialist: Optional[str] = None
    guidance_bullets: list[str] = []
    red_flags: list[str] = []
    explanation: Optional[dict] = None  # SHAP/LIME data for UI
    disclaimer: str = (
        "This assistant offers preliminary guidance only and is not a medical diagnosis. "
        "Consult qualified healthcare professionals for clinical decisions."
    )


class SymptomHistoryItem(BaseModel):
    id: str
    symptom_text: str
    top_conditions: list[ConditionPrediction]
    triage_level: str
    specialist: Optional[str]
    created_at: str

    class Config:
        from_attributes = True


class ExportRequest(BaseModel):
    history_ids: list[str]  # last N or specific IDs
