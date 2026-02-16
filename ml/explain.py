"""SHAP/LIME explainability for symptom classifier."""
import os
import numpy as np
from typing import List, Tuple

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(ROOT, "ml_models")

# Lazy SHAP import (heavy)
_shap_values_cache = {}


def _get_shap_explainer():
    import shap
    from ml.predict import get_pipeline
    pl = get_pipeline()
    model = pl["model"]
    # Use TreeExplainer for RandomForest
    return shap.TreeExplainer(model), pl["vectorizer"]


def explain_with_shap(
    symptom_bag: str,
    top_k: int = 10,
) -> dict:
    """
    Return feature importance for the prediction (top contributing terms).
    Keys: top_contributing_symptoms (list of str), feature_importance (list of {name, value}), rationale (str).
    """
    try:
        explainer, vectorizer = _get_shap_explainer()
    except Exception as e:
        return {
            "top_contributing_symptoms": symptom_bag.split()[:10],
            "feature_importance": [],
            "rationale": "Explanation could not be generated.",
            "error": str(e),
        }

    X = vectorizer.transform([symptom_bag])
    feature_names = vectorizer.get_feature_names_out()

    try:
        shap_vals = explainer.shap_values(X)
        # Multi-class: use mean abs across classes or class 0
        if isinstance(shap_vals, list):
            sv = np.mean(np.abs(shap_vals), axis=0)[0]
        else:
            sv = np.abs(shap_vals[0])
        indices = np.argsort(sv)[::-1][:top_k]
        fi = [
            {"name": feature_names[i], "value": float(sv[i])}
            for i in indices
            if sv[i] > 1e-6
        ]
        top_symptoms = [x["name"] for x in fi[:8]]
        rationale = "The prediction is most influenced by: " + ", ".join(top_symptoms[:5]) + "."
        return {
            "top_contributing_symptoms": top_symptoms,
            "feature_importance": fi,
            "rationale": rationale,
        }
    except Exception as e:
        return {
            "top_contributing_symptoms": symptom_bag.split()[:8],
            "feature_importance": [],
            "rationale": "Explanation could not be generated.",
            "error": str(e),
        }


def explain_with_lime(
    symptom_bag: str,
    num_features: int = 8,
) -> dict:
    """LIME text explainer fallback: highlight important tokens."""
    tokens = symptom_bag.split()
    # Simple heuristic: all tokens contribute equally for LIME placeholder
    fi = [{"name": t, "value": 1.0 / max(len(tokens), 1)} for t in tokens[:num_features]]
    return {
        "top_contributing_symptoms": tokens[:num_features],
        "feature_importance": fi,
        "rationale": "Important terms in your description: " + ", ".join(tokens[:5]) + ".",
    }
