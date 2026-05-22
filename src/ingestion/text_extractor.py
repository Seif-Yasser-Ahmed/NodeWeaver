import fitz  # PyMuPDF

def extract_chunks_from_pdf(pdf_path: str, chars_per_chunk: int = 6000, overlap: int = 500) -> list[str]:
    """Reads a PDF and yields overlapping text chunks to prevent context limits."""
    print(f"Extracting and chunking text from {pdf_path}...")
    try:
        doc = fitz.open(pdf_path)
        full_text = "".join(page.get_text() for page in doc)
        
        chunks = []
        start = 0
        text_length = len(full_text)
        
        while start < text_length:
            end = start + chars_per_chunk
            chunk = full_text[start:end]
            chunks.append(chunk)
            # Move the start pointer forward, but step back by the overlap amount
            start = end - overlap
            
        print(f"Split document into {len(chunks)} chunks.")
        return chunks
    except Exception as e:
        raise RuntimeError(f"Failed to read PDF: {e}")