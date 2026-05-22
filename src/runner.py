import os
import argparse
from config import RAW_DATA_DIR, VAULT_DIR, LLM_PROVIDER, INFERENCE_MODEL, INGESTION_MODEL
from ingestion.text_extractor import extract_chunks_from_pdf
from ingestion.vault_builder import build_obsidian_vault, merge_knowledge_graphs
from inference.query_engine import ask_knowledge_graph
from llm.client import generate_json
from ingestion.profiler import generate_custom_prompt

def run_ingestion(pdf_filename: str, domain_override: str = None):
    pdf_path = os.path.join(RAW_DATA_DIR, pdf_filename)
    if not os.path.exists(pdf_path):
        print(f"Error: Please place '{pdf_filename}' inside '{RAW_DATA_DIR}' first.")
        return
        
    chunks = extract_chunks_from_pdf(pdf_path)
    all_extracted_graphs = []
    
    # Pass the override to the profiler (requires a tiny update to profiler.py to accept it)
    model_info = f"{LLM_PROVIDER}/{INGESTION_MODEL}"
    custom_prompt = generate_custom_prompt(chunks, model_info, domain_override)
    
    for i, chunk in enumerate(chunks):
        print(f"Processing chunk {i+1} of {len(chunks)}...")
        prompt = custom_prompt.format(text=chunk)
        
        try:
            graph_json = generate_json(
                model=model_info,
                prompt=prompt,
                temperature=0.0
            )
            all_extracted_graphs.append(graph_json)
        except Exception as e:
            print(f"Skipping chunk {i+1} due to LLM error: {e}")
            
    print("Merging chunked graphs...")
    unified_graph = merge_knowledge_graphs(all_extracted_graphs)
    
    build_obsidian_vault(unified_graph, VAULT_DIR)

def run_inference(query: str):
    answer = ask_knowledge_graph(query)
    print("\n=== AI RESPONSE ===")
    print(answer)
    print("===================\n")

if __name__ == "__main__":
    os.makedirs(RAW_DATA_DIR, exist_ok=True)
    os.makedirs(VAULT_DIR, exist_ok=True)
    
    # Set up Argparse
    parser = argparse.ArgumentParser(description="NodeWeaver: Agentic GraphRAG Pipeline")
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    # Ingest Command
    ingest_parser = subparsers.add_parser("ingest", help="Ingest a PDF and build the knowledge graph")
    ingest_parser.add_argument("filename", type=str, help="Name of the PDF file in data/raw/")
    ingest_parser.add_argument("--domain", type=str, help="Manually force the domain (e.g., 'Legal Contract')", default=None)
    
    # Query Command
    query_parser = subparsers.add_parser("query", help="Query the local knowledge graph")
    query_parser.add_argument("question", type=str, help="Your question in quotes")
    
    args = parser.parse_args()
    
    if args.command == "ingest":
        run_ingestion(args.filename, args.domain)
    elif args.command == "query":
        run_inference(args.question)