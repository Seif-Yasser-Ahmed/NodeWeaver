import os
import re
from config import VAULT_DIR, INFERENCE_MODEL, LLM_PROVIDER
from llm.client import generate_text

def find_entry_nodes(query: str, vault_path: str) -> list[str]:
    """
    Scans filenames and titles in the vault to find the closest starting notes.
    For a complex setup, you could use BM25 or a mini local vector index here.
    """
    matched_files = []
    query_words = set(query.lower().split())
    
    for filename in os.listdir(vault_path):
        if filename.endswith(".md"):
            name_without_ext = filename[:-3]
            # Match if the filename is mentioned in the query, or query keywords match the filename
            if name_without_ext.lower() in query.lower() or any(word in name_without_ext.lower() for word in query_words):
                matched_files.append(filename)
                
    return matched_files

def extract_links_from_content(content: str) -> list[str]:
    """Extracts target file names from Obsidian [[wikilinks]]."""
    # Matches [[Link_Name]] or [[Link_Name|Alias]]
    pattern = r"\[\[(.*?)\]\]"
    links = re.findall(pattern, content)
    # Handle aliases (e.g., [[Module_A|Display Name]] -> Module_A)
    return [link.split("|")[0].strip() for link in links]

def load_note_with_dependencies(filename: str, vault_path: str, max_depth: int = 1, visited=None) -> dict:
    """
    Recursively loads a note and its linked dependencies up to a certain depth.
    Prevents infinite loops using the 'visited' set.
    """
    if visited is None:
        visited = set()
        
    if filename in visited or not os.path.exists(os.path.join(vault_path, filename)):
        return {}
        
    visited.add(filename)
    filepath = os.path.join(vault_path, filename)
    
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
        
    graph_context = {filename: content}
    
    # If we want to crawl deeper down the graph path
    if max_depth > 0:
        links = extract_links_from_content(content)
        for link in links:
            # Reconstruct the file name from the link
            linked_filename = f"{link}.md"
            dep_context = load_note_with_dependencies(linked_filename, vault_path, max_depth - 1, visited)
            graph_context.update(dep_context)
            
    return graph_context

def ask_knowledge_graph(query: str) -> str:
    """Orchestrates entry finding, graph traversal, and LLM execution."""
    # Step 1: Find where to look based on the query
    entry_files = find_entry_nodes(query, VAULT_DIR)
    
    if not entry_files:
        return "No relevant design modules found in the local knowledge base to answer this query."
    
    # Step 2: Traverse the graph to collect the core note + immediate dependencies (depth=1)
    full_context_dict = {}
    visited_tracker = set()
    for file in entry_files:
        notes = load_note_with_dependencies(file, VAULT_DIR, max_depth=1, visited=visited_tracker)
        full_context_dict.update(notes)
        
    # Step 3: Format the collected markdown files into a unified context string
    formatted_context = ""
    for filename, content in full_context_dict.items():
        formatted_context += f"\n--- SOURCE FILE: {filename} ---\n{content}\n"
        
    # Step 4: Construct the inference prompt
    system_prompt = f""" 
    Answer the user's query strictly using the structured documentation provided below.
    If the context contains dependencies or links, utilize them to explain the relationships completely.
    Cite the source files you used to construct your answer.

    DOCUMENTATION CONTEXT:
    {formatted_context}
    
    USER QUERY:
    {query}
    """
    
    # Step 5: Execute generation via LiteLLM gateway
    print(f"Generating answer using {len(full_context_dict)} cross-linked documentation notes...")
    model_info = f"{LLM_PROVIDER}/{INFERENCE_MODEL}"
    response = generate_text(model=model_info, prompt=system_prompt, temperature=0.2)
    return response