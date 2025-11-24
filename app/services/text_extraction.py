import os
import fitz  # PyMuPDF
import docx
import mammoth
from PIL import Image
import pytesseract


def extract_text_from_file(file_path: str) -> str:
    try:
        ext = os.path.splitext(file_path)[1].lower()

        if ext == ".pdf":
            return extract_from_pdf(file_path)

        if ext == ".docx":
            return extract_from_docx(file_path)

        if ext == ".doc":
            return extract_from_doc(file_path)

        if ext in [".png", ".jpg", ".jpeg"]:
            return extract_from_image(file_path)

        return ""
    except Exception:
        return ""


def extract_from_pdf(path: str) -> str:
    text = []
    with fitz.open(path) as pdf:
        for page in pdf:
            text.append(page.get_text())
    return "\n".join(text).strip()


def extract_from_docx(path: str) -> str:
    doc = docx.Document(path)
    return "\n".join(p.text for p in doc.paragraphs).strip()


def extract_from_doc(path: str) -> str:
    with open(path, "rb") as f:
        result = mammoth.extract_raw_text(f)
    return result.value.strip()


def extract_from_image(path: str) -> str:
    img = Image.open(path)
    return pytesseract.image_to_string(img).strip()
