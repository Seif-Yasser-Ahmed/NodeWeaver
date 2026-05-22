# src/llm/prompts.py

DOCUMENT_PROFILER_PROMPT = """
You are an expert data architect. {domain_instruction}

Define the strict ontology (categories of entities and relationships) that an AI should look for to build a comprehensive knowledge graph for this text.
Keep the entity and relationship types broad enough to be useful, but specific enough to capture the document's structure. Limit to 4-6 entity types and 3-5 relationship types.

Output strictly in this JSON format:
{{
    "domain": "The domain of the document",
    "entity_types": ["Type1", "Type2", "Type3"],
    "relationship_types": ["RELATION_1", "RELATION_2"]
}}

Document Sample:
{text_sample}
"""

UNIVERSAL_EXTRACTION_PROMPT = """
You are an expert knowledge extraction agent specializing in the domain of: {domain}.
Analyze the following text chunk and extract the core components to build a knowledge graph.

Target Entity Types to look for:
{entity_types}

Target Relationship Types:
{relationship_types}

For each extracted entity, provide:
1. "name": The exact, capitalized name of the entity.
2. "type": One of the Target Entity Types listed above.
3. "description": A concise summary based on the text.
4. "links_to": A list of other entity names it interacts with.

Output strictly in this JSON format:
{{
    "entities": [
        {{
            "name": "Entity_Name",
            "type": "Entity_Type",
            "description": "What it is/does.",
            "links_to": ["Other_Entity_1"]
        }}
    ]
}}

Text Chunk:
{text}
"""

# src/llm/prompts.py

ENTITY_RESOLUTION_PROMPT = """
You are an expert data ontologist. Look at the following list of extracted entity names from a system specification.
Many of these entities are duplicates, synonyms, or aliases of each other (e.g., 'ALU', 'Arithmetic Logic Unit', 'The ALU').

Group the aliases together and select a single, canonical name for each group. 

Output strictly in this JSON format:
{{
    "resolution_map": {{
        "Original_Name_1": "Canonical_Name",
        "Original_Name_2": "Canonical_Name",
        "Completely_Different_Entity": "Completely_Different_Entity"
    }}
}}

Entity List:
{entity_list}
"""

BATCH_CONDENSATION_PROMPT = """
You are an expert technical writer. Below is a JSON object containing multiple entities and their raw, duplicated descriptions extracted from a technical document.

For each entity, synthesize the raw descriptions into a single, cohesive, highly technical summary. 
- Retain ALL unique facts, constraints, and operational details.
- Completely remove repeated sentences and redundant context.

Output strictly in this JSON format:
{{
    "condensed_descriptions": {{
        "Entity_Name_1": "Clean, synthesized markdown summary...",
        "Entity_Name_2": "Clean, synthesized markdown summary..."
    }}
}}

Raw Entity Data:
{batch_data}
"""