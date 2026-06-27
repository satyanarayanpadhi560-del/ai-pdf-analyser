import fitz  # PyMuPDF
import os


def extract_text(filepath):
    text = ""
    try:
        doc = fitz.open(filepath)
        for page in doc:
            text += page.get_text()
        doc.close()
    except Exception as e:
        raise RuntimeError(f"PDF extraction failed: {e}")
    return text


def get_pdf_stats(filepath, text=None):
    try:
        doc = fitz.open(filepath)
        page_count = doc.page_count
        doc.close()
    except Exception:
        page_count = 0

    if text is None:
        text = extract_text(filepath)

    words = text.split()
    word_count = len(words)
    char_count = len(text)
    sentence_count = len([s for s in text.split(".") if s.strip()])
    file_size_kb = round(os.path.getsize(filepath) / 1024, 2)

    return {
        "page_count": page_count,
        "word_count": word_count,
        "char_count": char_count,
        "sentence_count": sentence_count,
        "file_size_kb": file_size_kb
    }
