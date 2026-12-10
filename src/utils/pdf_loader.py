from pathlib import Path

import fitz


def extract_text_from_pdf(path: str | Path) -> str:
    """Extract text from a PDF file using PyMuPDF."""
    with fitz.open(path) as document:
        return "\n".join(page.get_text() for page in document)
