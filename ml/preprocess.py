"""NLP preprocessing: tokenization, symptom normalization, synonym expansion."""
import re
import os
from typing import List

# Optional: NLTK stopwords (download on first use)
try:
    import nltk
    nltk.data.path.append(os.path.join(os.path.dirname(__file__), "..", "nltk_data"))
    try:
        from nltk.corpus import stopwords
        STOP = set(stopwords.words("english"))
    except Exception:
        STOP = set()
except Exception:
    STOP = set()

# Fallback stopwords if NLTK not available
STOP = STOP or {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "could",
    "should", "may", "might", "must", "shall", "can", "need", "dare",
    "to", "of", "in", "for", "on", "with", "at", "by", "from", "as",
    "into", "through", "during", "before", "after", "above", "below",
}


def load_synonyms(synonyms_path: str) -> dict:
    """Load canonical -> [synonyms] map from CSV."""
    synonym_map = {}
    if not os.path.exists(synonyms_path):
        return synonym_map
    with open(synonyms_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    if not lines or "canonical" in lines[0].lower():
        lines = lines[1:]
    for line in lines:
        line = line.strip()
        if not line:
            continue
        parts = [p.strip() for p in line.split(",")]
        if len(parts) >= 2:
            can = parts[0].lower()
            syn = parts[1].lower()
            if can not in synonym_map:
                synonym_map[can] = [can]
            if syn not in synonym_map[can]:
                synonym_map[can].append(syn)
    return synonym_map


def normalize_text(text: str) -> str:
    """Lowercase, collapse whitespace, remove non-alphanumeric (keep spaces)."""
    if not text:
        return ""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def tokenize(text: str, remove_stop: bool = False) -> List[str]:
    """Tokenize and optionally remove stopwords."""
    text = normalize_text(text)
    tokens = text.split()
    if remove_stop:
        tokens = [t for t in tokens if t not in STOP and len(t) > 1]
    return tokens


def expand_with_synonyms(tokens: List[str], synonym_map: dict) -> List[str]:
    """Add canonical forms for known synonyms so vectorizer sees same term."""
    out = list(tokens)
    syn_to_canonical = {}
    for canon, syns in synonym_map.items():
        for s in syns:
            syn_to_canonical[s] = canon
    for t in tokens:
        if t in syn_to_canonical:
            c = syn_to_canonical[t]
            if c not in out:
                out.append(c)
    return out


def symptom_phrase_to_bag(text: str, synonym_map: dict | None = None) -> str:
    """Convert free-text symptom description to space-separated bag of normalized tokens."""
    tokens = tokenize(text, remove_stop=True)
    if synonym_map:
        tokens = expand_with_synonyms(tokens, synonym_map)
    return " ".join(tokens) if tokens else ""
