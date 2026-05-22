import os
import sys
from config import RAW_DATA_DIR, VAULT_DIR,  LLM_PROVIDER, INFERENCE_MODEL, INGESTION_MODEL
from ingestion.text_extractor import extract_chunks_from_pdf
from ingestion.vault_builder import build_obsidian_vault, merge_knowledge_graphs
from inference.query_engine import ask_knowledge_graph
from llm.client import generate_json
# from llm.prompts import INGESTION_EXTRACTION_PROMPT
from llm.prompts import DOCUMENT_PROFILER_PROMPT, UNIVERSAL_EXTRACTION_PROMPT
from ingestion.profiler import generate_custom_prompt

def run_ingestion(pdf_filename: str):
    pdf_path = os.path.join(RAW_DATA_DIR, pdf_filename)
    if not os.path.exists(pdf_path):
        print(f"Error: Please place '{pdf_filename}' inside '{RAW_DATA_DIR}' first.")
        return
        
    # 1. Get chunked text
    chunks = extract_chunks_from_pdf(pdf_path)
    
    all_extracted_graphs = []
    custom_prompt = generate_custom_prompt(chunks, f"{LLM_PROVIDER}/{INGESTION_MODEL}")
    # 2. Map: Extract entities from each chunk
    for i, chunk in enumerate(chunks):
        print(f"Processing chunk {i+1} of {len(chunks)}...")
        prompt = custom_prompt.format(text=chunk)
        
        try:
            model_info = f"{LLM_PROVIDER}/{INGESTION_MODEL}"
            graph_json = generate_json(
                model=model_info,
                prompt=prompt,
                temperature=0.0 # Strict extraction
            )
            all_extracted_graphs.append(graph_json)
        except Exception as e:
            print(f"Skipping chunk {i+1} due to LLM error: {e}")
            
    # 3. Reduce: Merge all chunks into one cohesive graph
    print("Merging chunked graphs...")
    unified_graph = merge_knowledge_graphs(all_extracted_graphs)
    
    # 4. Write Vault
    build_obsidian_vault(unified_graph, VAULT_DIR)

def run_inference(query: str):
    answer = ask_knowledge_graph(query)
    print("\n=== AI RESPONSE ===")
    print(answer)
    print("===================\n")

if __name__ == "__main__":
    os.makedirs(RAW_DATA_DIR, exist_ok=True)
    os.makedirs(VAULT_DIR, exist_ok=True)
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python runner.py ingest <filename.pdf>")
        print("  python runner.py query \"Your question here\"")
        sys.exit(1)
        
    command = sys.argv[1]
    
    if command == "ingest":
        target_pdf = sys.argv[2] if len(sys.argv) > 2 else "design_spec.pdf"
        run_ingestion(target_pdf)
    elif command == "query":
        if len(sys.argv) < 3:
            print("Error: Please provide a query string enclosed in quotes.")
            sys.exit(1)
        target_query = sys.argv[2]
        run_inference(target_query)
    else:
        print(f"Unknown command: {command}")