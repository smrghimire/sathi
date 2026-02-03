import os
from typing import List

from bs4 import BeautifulSoup
from PIL import Image
from pypdf import PdfReader
from docx import Document
from pptx import Presentation
from openpyxl import load_workbook

from .ocr import ocr_image, ocr_pdf


def extract_pdf_pages(path: str) -> List[str]:
    reader = PdfReader(path)
    pages = []
    for page in reader.pages:
        text = page.extract_text() or ""
        pages.append(text.strip())

    if all(not p for p in pages):
        return ocr_pdf(path)
    return pages


def extract_image(path: str) -> List[str]:
    img = Image.open(path)
    return [ocr_image(img)]


def extract_docx(path: str) -> List[str]:
    doc = Document(path)
    text = "\n".join(p.text for p in doc.paragraphs if p.text)
    return [text]


def extract_pptx(path: str) -> List[str]:
    prs = Presentation(path)
    pages = []
    for slide in prs.slides:
        texts = []
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                if shape.text:
                    texts.append(shape.text)
        pages.append("\n".join(texts))
    return pages


def extract_xlsx(path: str) -> List[str]:
    wb = load_workbook(path, data_only=True)
    pages = []
    for sheet in wb.worksheets:
        rows = []
        for row in sheet.iter_rows(values_only=True):
            row_text = [str(c) for c in row if c is not None]
            if row_text:
                rows.append("\t".join(row_text))
        pages.append("\n".join(rows))
    return pages


def extract_html(path: str) -> List[str]:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        soup = BeautifulSoup(f.read(), "lxml")
    for script in soup(["script", "style"]):
        script.extract()
    text = soup.get_text("\n")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return ["\n".join(lines)]


def extract_text_pages(path: str) -> List[str]:
    ext = os.path.splitext(path)[1].lower()
    if ext in [".pdf"]:
        return extract_pdf_pages(path)
    if ext in [".png", ".jpg", ".jpeg", ".tiff", ".bmp"]:
        return extract_image(path)
    if ext in [".docx"]:
        return extract_docx(path)
    if ext in [".pptx"]:
        return extract_pptx(path)
    if ext in [".xlsx"]:
        return extract_xlsx(path)
    if ext in [".html", ".htm"]:
        return extract_html(path)
    raise ValueError(f"Unsupported file type: {ext}")
