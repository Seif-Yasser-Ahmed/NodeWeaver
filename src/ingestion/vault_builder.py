import os

def merge_knowledge_graphs(all_chunk_graphs: list[dict]) -> dict:
    """
    Reduces multiple graph extracts into a single unified graph.
    If 'ALU' is found in Chunk 1 and Chunk 5, their descriptions and links are combined.
    """
    merged_entities = {}
    
    for graph in all_chunk_graphs:
        entities = graph.get("entities", [])
        for entity in entities:
            name = str(entity["name"]).strip().upper() # Normalize names
            
            if name not in merged_entities:
                merged_entities[name] = {
                    "name": name,
                    "type": entity.get("type", "Unknown"),
                    "description": entity.get("description", ""),
                    "links_to": set(entity.get("links_to", [])) # Use a set to prevent duplicate links
                }
            else:
                # Append new description context if the entity already exists
                merged_entities[name]["description"] += f"\n\nAdditional Context: {entity.get('description', '')}"
                # Merge links
                merged_entities[name]["links_to"].update(entity.get("links_to", []))
                
    # Convert sets back to lists for JSON/Markdown compatibility
    final_entities = []
    for data in merged_entities.values():
        data["links_to"] = list(data["links_to"])
        final_entities.append(data)
        
    return {"entities": final_entities}

def build_obsidian_vault(graph_data: dict, vault_path: str):
    """Converts the unified JSON graph into linked Markdown files."""
    print(f"Building Obsidian vault at {vault_path}...")
    os.makedirs(vault_path, exist_ok=True)
    
    entities = graph_data.get("entities", [])
    
    for entity in entities:
        safe_name = str(entity["name"]).replace(" ", "_").replace("/", "-")
        filepath = os.path.join(vault_path, f"{safe_name}.md")
        
        connections = entity.get("links_to", [])
        wikilinks = "\n".join([f"- [[{str(link).replace(' ', '_').upper()}]]" for link in connections])
        if not wikilinks:
            wikilinks = "None explicitly stated."

        # Add the extracted 'type' to the YAML frontmatter
        entity_type = entity.get("type", "Module")
        
        markdown_content = f"""---
type: {entity_type}
status: drafted_by_agent
---
# {entity["name"]}

## Description
{entity["description"]}

## Dependencies / Connections
{wikilinks}
"""
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(markdown_content)
            
    print(f"Successfully created {len(entities)} merged, linked notes.")