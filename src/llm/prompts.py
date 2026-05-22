# 1. The Profiler Prompt (Used once per document)
DOCUMENT_PROFILER_PROMPT = """
You are an expert data architect. Analyze the following sample from a document and determine its domain.
Define the strict ontology (categories of entities and relationships) that an AI should look for to build a comprehensive knowledge graph.

Keep the entity and relationship types broad enough to be useful, but specific enough to capture the document's structure. Limit to 4-6 entity types and 3-5 relationship types.

Output strictly in this JSON format:
{{
    "domain": "e.g., Legal Contract, Medical Research, Hardware Specification, Fantasy Novel",
    "entity_types": ["Type1", "Type2", "Type3"],
    "relationship_types": ["RELATION_1", "RELATION_2"]
}}

Document Sample:
{text_sample}
"""

# 2. The Universal Extraction Template (Used for every chunk)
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
3. "description": A concise summary based on the text, make it explain all related parts to this entity.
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