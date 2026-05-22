from llm.client import generate_json
from llm.prompts import DOCUMENT_PROFILER_PROMPT, UNIVERSAL_EXTRACTION_PROMPT

def generate_custom_prompt(chunks: list[str], model: str) -> str:
    """
    Reads the first chunk of the document to auto-detect the domain and ontology,
    then generates a customized extraction prompt.
    """
    print("Auto-profiling document to determine dynamic prompt...")
    
    # Grab the first chunk (or first 2 chunks) as a sample
    if chunks:
        if len(chunks) > 1:
            sample_text = "\n\n".join(chunks[:2]) # Use first 2 chunks for better context
        else:
            sample_text = chunks[0]
    else:
        sample_text = ""
    # sample_text = chunks[0] if chunks else ""
    
    # 1. Ask the LLM to profile the document
    profiler_prompt = DOCUMENT_PROFILER_PROMPT.format(text_sample=sample_text)
    
    ontology = generate_json(
        model=model,
        prompt=profiler_prompt,
        temperature=0.1
    )
    
    print(f"Detected Domain: {ontology.get('domain', 'Unknown')}")
    print(f"Entity Types: {ontology.get('entity_types', [])}")
    
    # 2. Inject the detected ontology into the universal template
    entity_list = "\n".join([f"- {et}" for et in ontology.get("entity_types", [])])
    rel_list = "\n".join([f"- {rt}" for rt in ontology.get("relationship_types", [])])
    
    customized_prompt = UNIVERSAL_EXTRACTION_PROMPT.format(
        domain=ontology.get("domain", "General Knowledge"),
        entity_types=entity_list,
        relationship_types=rel_list,
        text="{text}" # Leave this placeholder for the chunk loop later!
    )
    
    return customized_prompt