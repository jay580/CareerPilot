import fitz  # PyMuPDF
import re

def extract_text_from_pdf(pdf_path: str) -> str:
    """Extracts and cleans text from a PDF file."""
    doc = fitz.open(pdf_path)
    full_text = []
    
    for page in doc:
        # "blocks" or standard text extraction preserves reading order well
        text = page.get_text("text")
        full_text.append(text)
        
    doc.close()
    raw_text = "\n".join(full_text)
    
    # Clean excessive whitespace/newlines while keeping paragraph structure
    cleaned_text = re.sub(r'\n{3,}', '\n\n', raw_text).strip()
    return cleaned_text