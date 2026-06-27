import re
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

_model = None


def get_model():
    global _model
    if _model is None:
        try:
            from sentence_transformers import SentenceTransformer
            _model = SentenceTransformer("all-MiniLM-L6-v2")
        except Exception:
            _model = False
    return _model


def split_sentences(text):
    text = re.sub(r"\s+", " ", text).strip()
    sentences = re.split(r"(?<=[.!?])\s+", text)
    return [s.strip() for s in sentences if len(s.strip()) > 20]


def tfidf_fallback_summary(sentences, top_n):
    from sklearn.feature_extraction.text import TfidfVectorizer
    vectorizer = TfidfVectorizer(stop_words="english")
    matrix = vectorizer.fit_transform(sentences)
    scores = matrix.sum(axis=1).A1
    ranked_idx = np.argsort(scores)[::-1][:top_n]
    ranked_idx = sorted(ranked_idx)
    return " ".join([sentences[i] for i in ranked_idx])


def summarize_text(text, top_n=5):
    sentences = split_sentences(text)
    if not sentences:
        return "No content available to summarize."

    if len(sentences) <= top_n:
        return " ".join(sentences)

    model = get_model()
    if not model:
        return tfidf_fallback_summary(sentences, top_n)

    try:
        embeddings = model.encode(sentences)
        sim_matrix = cosine_similarity(embeddings)
        scores = sim_matrix.sum(axis=1)
        ranked_idx = np.argsort(scores)[::-1][:top_n]
        ranked_idx = sorted(ranked_idx)
        summary = " ".join([sentences[i] for i in ranked_idx])
        return summary
    except Exception:
        return tfidf_fallback_summary(sentences, top_n)
