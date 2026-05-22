# src/ingestion/profiler.py

from llm.client import generate_json
from llm.prompts import DOCUMENT_PROFILER_PROMPT, UNIVERSAL_EXTRACTION_PROMPT

def generate_custom_prompt(chunks: list[str], model: str, domain_override: str = None) -> str:
    """
    Reads the first chunk of the document to auto-detect the domain and ontology,
    then generates a customized extraction prompt.
    If domain_override is provided, it forces the AI to build an ontology for that specific domain.
    """

    if not chunks:
        print("Warning: No text chunks provided for profiling. Defaulting to generic ontology.")
        sample_text = ""
    elif len(chunks) > 1:
        # if len(chunks) > 1:
        print("Multiple chunks detected. Using the first 3 chunks for profiling...")
        sample_text = chunks[:3]
    elif len(chunks) == 1:
        print("Only one chunk detected. Using it for profiling...")
        sample_text = chunks[0]
    else:
        print("No chunks detected. Defaulting to empty text for profiling...")
        sample_text = ""
    # sample_text = chunks[0] if chunks else ""
    
    # 1. Determine the instruction based on user input
    if domain_override:
        print(f"Domain Override active: Forcing ontology generation for '{domain_override}'...")
        instruction = f"The user has specified that this document belongs to the domain: '{domain_override}'. Do not guess the domain. Use this exact domain and define the ontology for it."
    else:
        print("Auto-profiling document to determine domain and dynamic prompt...")
        instruction = "Analyze the following sample from a document and determine its domain."
    
    # 2. Ask the LLM to profile the document and generate the ontology
    profiler_prompt = DOCUMENT_PROFILER_PROMPT.format(
        domain_instruction=instruction,
        text_sample=sample_text
    )
    
    ontology = generate_json(
        model=model,
        prompt=profiler_prompt,
        temperature=0.1
    )
    
    detected_domain = ontology.get('domain', domain_override or 'Unknown')
    
    print(f"Domain: {detected_domain}")
    print(f"Entity Types: {ontology.get('entity_types', [])}")
    
    # 3. Inject the detected/forced ontology into the universal template
    entity_list = "\n".join([f"- {et}" for et in ontology.get("entity_types", [])])
    rel_list = "\n".join([f"- {rt}" for rt in ontology.get("relationship_types", [])])
    
    customized_prompt = UNIVERSAL_EXTRACTION_PROMPT.format(
        domain=detected_domain,
        entity_types=entity_list,
        relationship_types=rel_list,
        text="{text}" # Leave this placeholder for the chunk loop in runner.py!
    )
    
    return customized_prompt