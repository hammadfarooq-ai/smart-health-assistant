"""Train symptom->condition classifier and save pipeline (vectorizer + model + metadata)."""
import os
import json
import pickle
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, top_k_accuracy_score
from sklearn.preprocessing import LabelEncoder

# Add project root
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(ROOT, "data", "symptom_condition_data.csv")
SYN_PATH = os.path.join(ROOT, "data", "symptom_synonyms.csv")
MODEL_DIR = os.path.join(ROOT, "ml_models")
os.makedirs(MODEL_DIR, exist_ok=True)

import sys
sys.path.insert(0, ROOT)
from ml.preprocess import load_synonyms, symptom_phrase_to_bag


def load_data():
    df = pd.read_csv(DATA_PATH)
    df = df.dropna(subset=["symptom_text", "condition"])
    df["symptom_text"] = df["symptom_text"].astype(str).str.strip()
    df["condition"] = df["condition"].astype(str).str.strip()
    return df


def main():
    df = load_data()
    synonym_map = load_synonyms(SYN_PATH)

    # Normalize symptom text to bag of terms (same as inference)
    df["symptom_bag"] = df["symptom_text"].apply(
        lambda x: symptom_phrase_to_bag(x, synonym_map) or x.lower()
    )

    X = df["symptom_bag"].values
    y = df["condition"].values
    triage = df["triage_level"].values
    specialist = df["specialist"].values

    le = LabelEncoder()
    y_enc = le.fit_transform(y)

    # Condition -> triage, specialist (first occurrence in dataset)
    condition_meta = {}
    for _, row in df.iterrows():
        c = row["condition"]
        if c not in condition_meta:
            condition_meta[c] = {"triage_level": row["triage_level"], "specialist": row["specialist"]}

    X_train, X_test, y_train, y_test = train_test_split(
        X, y_enc, test_size=0.2, random_state=42, stratify=y_enc
    )

    vectorizer = TfidfVectorizer(
        max_features=2000,
        ngram_range=(1, 2),
        min_df=1,
        max_df=0.95,
        sublinear_tf=True,
    )
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    clf = RandomForestClassifier(n_estimators=150, max_depth=20, random_state=42, n_jobs=-1)
    clf.fit(X_train_vec, y_train)

    y_pred = clf.predict(X_test_vec)
    acc = accuracy_score(y_test, y_pred)
    top3 = top_k_accuracy_score(y_test, clf.predict_proba(X_test_vec), k=3, labels=np.arange(len(le.classes_)))
    print(f"Accuracy: {acc:.3f}, Top-3 accuracy: {top3:.3f}")

    pipeline = {
        "vectorizer": vectorizer,
        "model": clf,
        "label_encoder": le,
        "condition_meta": condition_meta,
        "classes_": list(le.classes_),
    }
    path = os.path.join(MODEL_DIR, "symptom_pipeline.pkl")
    with open(path, "wb") as f:
        pickle.dump(pipeline, f)

    with open(os.path.join(MODEL_DIR, "condition_meta.json"), "w", encoding="utf-8") as f:
        json.dump(condition_meta, f, indent=2)

    print(f"Saved pipeline to {path}")


if __name__ == "__main__":
    main()
