import os
from config import RAW_DATA_DIR, VAULT_DIR, LLM_MODEL, LLM_PROVIDER
from ingestion.text_extractor import extract_text_from_pdf
from ingestion.vault_builder import build_obsidian_vault
from llm.client import generate_json
from llm.prompts import INGESTION_EXTRACTION_PROMPT

def run_ingestion(pdf_filename: str):
    pdf_path = os.path.join(RAW_DATA_DIR, pdf_filename)
    
    # 1. Extract text
    spec_text = extract_text_from_pdf(pdf_path)
    
    # 2. Format prompt
    prompt = INGESTION_EXTRACTION_PROMPT.format(text=spec_text)
    model_info = f"{LLM_PROVIDER}/{LLM_MODEL}"
    # 3. Call LLM for extraction
    graph_json = generate_json(
        model=model_info,
        prompt=prompt,
        temperature=0.1
    )
    
    # 4. Write Vault
    print("Building Obsidian vault...")
    build_obsidian_vault(graph_json, VAULT_DIR)

if __name__ == "__main__":
    # Ensure directories exist
    os.makedirs(RAW_DATA_DIR, exist_ok=True)
    os.makedirs(VAULT_DIR, exist_ok=True)
    
    # Example usage (Make sure this file exists in data/raw/)
    TARGET_PDF = "AHB-Lite_SPEC.pdf" 
    
    if os.path.exists(os.path.join(RAW_DATA_DIR, TARGET_PDF)):
        run_ingestion(TARGET_PDF)
    else:
        print(f"Please place {TARGET_PDF} in the {RAW_DATA_DIR} directory and try again.")