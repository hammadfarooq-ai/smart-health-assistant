"""Inference: load pipeline, predict top-k conditions, triage, specialist, and build explanation."""
import os
import pickle
import json
from typing import List, Tuple, Optional

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(ROOT, "ml_models")
PIPELINE_PATH = os.path.join(MODEL_DIR, "symptom_pipeline.pkl")
META_PATH = os.path.join(MODEL_DIR, "condition_meta.json")

_pipeline = None
_condition_meta = None


def _load_pipeline():
    global _pipeline, _condition_meta
    if _pipeline is not None:
        return
    if not os.path.exists(PIPELINE_PATH):
        raise FileNotFoundError(
            f"Model not found at {PIPELINE_PATH}. Run: python -m ml.train_model"
        )
    with open(PIPELINE_PATH, "rb") as f:
        _pipeline = pickle.load(f)
    if os.path.exists(META_PATH):
        with open(META_PATH, "r", encoding="utf-8") as f:
            _condition_meta = json.load(f)
    else:
        _condition_meta = _pipeline.get("condition_meta") or {}


def get_pipeline():
    _load_pipeline()
    return _pipeline


def get_condition_meta():
    _load_pipeline()
    return _condition_meta or {}


def predict_top_k(
    symptom_bag: str,
    k: int = 3,
) -> Tuple[List[Tuple[str, float]], Optional[dict]]:
    """
    symptom_bag: space-separated preprocessed symptom tokens.
    Returns ([(condition, confidence), ...], explanation_dict).
    """
    pl = get_pipeline()
    vec = pl["vectorizer"]
    model = pl["model"]
    le = pl["label_encoder"]
    meta = get_condition_meta()

    X = vec.transform([symptom_bag])
    probs = model.predict_proba(X)[0]
    indices = np.argsort(probs)[::-1][:k]
    classes = le.classes_

    top = [(str(classes[i]), float(probs[i])) for i in indices]

    # Build explanation: feature contributions (for SHAP we'll add in explainer)
    feature_names = np.array(vec.get_feature_names_out())
    # Which terms from input are in vocabulary and their idf-ish importance
    tokens = symptom_bag.split()
    contrib = []
    for t in tokens:
        if t in vec.vocabulary_:
            idx = vec.vocabulary_[t]
            # Approximate: use coefficient from first class or mean
            contrib.append({"symptom": t, "weight": float(np.mean(probs))})
    explanation = {
        "top_contributing_symptoms": list(dict.fromkeys([c["symptom"] for c in contrib[:10]])),
        "rationale": f"Based on reported symptoms: {symptom_bag[:100]}...",
    }
    return top, explanation


def get_triage_and_specialist(
    top_condition: str,
    age: Optional[int] = None,
    risk_flags: Optional[List[str]] = None,
) -> Tuple[str, str]:
    """Get triage level and specialist; apply rules (e.g. pediatric)."""
    meta = get_condition_meta()
    row = meta.get(top_condition, {})
    triage = row.get("triage_level") or "see_gp"
    specialist = row.get("specialist") or "General Practitioner"

    # Rule: fever + age < 5 -> pediatrician
    if age is not None and age < 5 and "fever" in top_condition.lower():
        specialist = "Pediatrician"
        if triage == "self_care":
            triage = "see_gp"

    if risk_flags:
        if "pregnancy" in risk_flags and "Pregnancy" in top_condition:
            specialist = "OB-GYN"
            triage = "urgent_care" if triage != "self_care" else "see_gp"

    return triage, specialist


def get_guidance_and_red_flags(
    triage: str,
    top_conditions: List[Tuple[str, float]],
) -> Tuple[List[str], List[str]]:
    """Return guidance bullets and red-flag warnings."""
    guidance = []
    red_flags = []

    if triage == "urgent_care":
        red_flags.append("This may require urgent evaluation. Consider emergency care if severe.")
        guidance.append("Seek urgent/emergency care as recommended.")
    elif triage == "see_gp":
        guidance.append("Schedule a visit with your doctor or the recommended specialist.")
        guidance.append("Note down symptom duration and severity for your appointment.")
    else:
        guidance.append("These suggestions are for self-care only. See a doctor if symptoms worsen or persist.")
        guidance.append("Rest and fluids are often helpful for mild illness.")

    return guidance, red_flags
