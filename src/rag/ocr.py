from typing import List

from paddleocr import PaddleOCR
from pdf2image import convert_from_path
from PIL import Image

from .config import settings

_ocr = None


def _get_ocr() -> PaddleOCR:
    global _ocr
    if _ocr is None:
        _ocr = PaddleOCR(lang=settings.ocr_lang, use_gpu=True)
    return _ocr


def ocr_image(image: Image.Image) -> str:
    ocr = _get_ocr()
    result = ocr.ocr(image, cls=False)
    lines = []
    for block in result:
        for line in block:
            text = line[1][0]
            if text:
                lines.append(text)
    return "\n".join(lines)


def ocr_pdf(path: str) -> List[str]:
    pages = convert_from_path(path)
    page_texts: List[str] = []
    for page_image in pages:
        page_texts.append(ocr_image(page_image))
    return page_texts
