import fitz  # PyMuPDF

def extract_text_from_pdf(pdf_path: str) -> str:
    """Reads a PDF and returns its full text."""
    print(f"Extracting text from {pdf_path}...")
    try:
        doc = fitz.open(pdf_path)
        text = "".join(page.get_text() for page in doc)
        return text
    except Exception as e:
        raise RuntimeError(f"Failed to read PDF: {e}")