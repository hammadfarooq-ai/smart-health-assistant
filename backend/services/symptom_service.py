"""Symptom analysis service: preprocessing -> ML -> rules -> explainability."""
import os
import sys
from typing import Optional

# Ensure project root on path
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from backend.schemas.symptoms import SymptomInput, SymptomResult, ConditionPrediction


def _get_symptom_bag(text: str) -> str:
    from ml.preprocess import load_synonyms, symptom_phrase_to_bag
    syn_path = os.path.join(ROOT, "data", "symptom_synonyms.csv")
    syn = load_synonyms(syn_path)
    return symptom_phrase_to_bag(text, syn) or text.lower().strip()


def _run_prediction(symptom_bag: str, age: Optional[int], risk_flags: Optional[list]) -> SymptomResult:
    from ml.predict import (
        predict_top_k,
        get_triage_and_specialist,
        get_guidance_and_red_flags,
        get_condition_meta,
    )
    from ml.explain import explain_with_shap

    top, raw_expl = predict_top_k(symptom_bag, k=3)
    if not top:
        return SymptomResult(
            top_conditions=[],
            triage_level="see_gp",
            specialist="General Practitioner",
            guidance_bullets=["Please provide more symptom details for a better assessment."],
            red_flags=[],
            explanation={"rationale": "Insufficient data."},
        )

    top_condition = top[0][0]
    triage, specialist = get_triage_and_specialist(top_condition, age=age, risk_flags=risk_flags)
    guidance, red_flags = get_guidance_and_red_flags(triage, top)

    # Explainability (SHAP; fallback to simple)
    try:
        expl = explain_with_shap(symptom_bag, top_k=10)
    except Exception:
        expl = raw_expl or {"rationale": "Based on your reported symptoms."}

    return SymptomResult(
        top_conditions=[ConditionPrediction(condition=c, confidence=conf) for c, conf in top],
        triage_level=triage,
        specialist=specialist,
        guidance_bullets=guidance,
        red_flags=red_flags,
        explanation=expl,
    )


def analyze_symptoms(input_data: SymptomInput) -> SymptomResult:
    """Full pipeline: text -> bag -> predict -> triage -> guidance -> explain."""
    symptom_bag = _get_symptom_bag(input_data.symptom_text)
    if not symptom_bag.strip():
        return SymptomResult(
            top_conditions=[],
            triage_level="see_gp",
            specialist="General Practitioner",
            guidance_bullets=["Please describe your symptoms in more detail (e.g. fever, headache, duration)."],
            red_flags=[],
            explanation=None,
        )
    try:
        return _run_prediction(
            symptom_bag,
            age=input_data.age,
            risk_flags=input_data.risk_flags,
        )
    except FileNotFoundError as e:
        return SymptomResult(
            top_conditions=[],
            triage_level="see_gp",
            specialist="General Practitioner",
            guidance_bullets=[
                "Model not yet trained. Run from project root: python -m ml.train_model",
            ],
            red_flags=[],
            explanation={"rationale": str(e)},
        )
