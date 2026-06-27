import re
import nltk
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer

try:
    stopwords.words("english")
except LookupError:
    nltk.download("stopwords", quiet=True)

try:
    nltk.data.find("tokenizers/punkt")
except LookupError:
    nltk.download("punkt", quiet=True)

STOPWORDS = set(stopwords.words("english"))


def clean_text(text):
    text = re.sub(r"[^a-zA-Z\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.lower().strip()


def extract_keywords(text, top_n=15):
    try:
        cleaned = clean_text(text)
        if not cleaned:
            return []

        vectorizer = TfidfVectorizer(
            stop_words=list(STOPWORDS),
            max_features=2000,
            ngram_range=(1, 2)
        )
        tfidf_matrix = vectorizer.fit_transform([cleaned])
        scores = tfidf_matrix.toarray()[0]
        feature_names = vectorizer.get_feature_names_out()

        ranked = sorted(zip(feature_names, scores), key=lambda x: x[1], reverse=True)
        keywords = [word for word, score in ranked[:top_n] if score > 0]
        return keywords
    except Exception as e:
        return []
