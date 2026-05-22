INGESTION_EXTRACTION_PROMPT = """
You are an expert document understander. 
Analyze the following pdf and extract the core components.

For each component, provide:
1. "name": The name of the module or entity.
2. "description": A concise summary of its purpose.
3. "links_to": A list of other module names that this component interacts with or depends on.

Output strictly in this JSON format:
{{
    "entities": [
        {{
            "name": "Component_Name",
            "description": "What it does.",
            "links_to": ["Other_Component_1", "Other_Component_2"]
        }}
    ]
}}

Specification Text:
{text}
"""
