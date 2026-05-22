import os
import json
from llm.client import generate_json
from llm.prompts import ENTITY_RESOLUTION_PROMPT, BATCH_CONDENSATION_PROMPT


def merge_knowledge_graphs(all_chunk_graphs: list[dict], model: str) -> dict:
    """
    Reduces multiple graph extracts into a single unified graph using AI for deduplication and batched summarization.
    """
    print("Step A: Aggregating raw entities...")
    raw_entities = {}

    for graph in all_chunk_graphs:
        for entity in graph.get("entities", []):
            name = str(entity["name"]).strip().upper()
            if name not in raw_entities:
                raw_entities[name] = []
            raw_entities[name].append(entity)

    print(
        f"Step B: Performing AI Entity Resolution on {len(raw_entities)} raw entities...")
    entity_names = list(raw_entities.keys())

    resolution_prompt = ENTITY_RESOLUTION_PROMPT.replace(
        "{entity_list}", "\n".join(entity_names))

    try:
        resolution_data = generate_json(
            model=model, prompt=resolution_prompt, temperature=0.0)
        resolution_map = resolution_data.get("resolution_map", {})
    except Exception as e:
        print(f"Error during entity resolution: {e}. Defaulting to raw names.")
        resolution_map = {}

    print("Step C: Mapping Links and Condensing Context in Batches...")
    merged_entities = {}

    for original_name, instances in raw_entities.items():

        canonical_name = resolution_map.get(original_name, original_name)

        if canonical_name not in merged_entities:
            merged_entities[canonical_name] = {
                "name": canonical_name,
                "type": instances[0].get("type", "Unknown"),  # Grab first type
                "raw_descriptions": [],
                "links_to": set()
            }

        for instance in instances:
            if instance.get("description"):
                merged_entities[canonical_name]["raw_descriptions"].append(
                    instance["description"])

            for link in instance.get("links_to", []):
                link_upper = str(link).strip().upper()
                canonical_link = resolution_map.get(link_upper, link_upper)
                merged_entities[canonical_name]["links_to"].add(canonical_link)

    final_entities = []
    needs_condensation = {}

    for name, data in merged_entities.items():
        if len(data["raw_descriptions"]) > 1:
            needs_condensation[name] = data["raw_descriptions"]
        else:
            clean_desc = data["raw_descriptions"][0] if data["raw_descriptions"] else ""
            final_entities.append({
                "name": name,
                "type": data["type"],
                "description": clean_desc,
                "links_to": list(data["links_to"])
            })

    batch_size = 15
    entities_to_process = list(needs_condensation.items())

    for i in range(0, len(entities_to_process), batch_size):
        batch = entities_to_process[i:i + batch_size]
        print(
            f"Condensing batch {i//batch_size + 1} (Entities {i+1} to {min(i+batch_size, len(entities_to_process))})...")

        batch_dict = {name: descriptions for name, descriptions in batch}
        batch_json_str = json.dumps(batch_dict, indent=2)

        prompt = BATCH_CONDENSATION_PROMPT.replace(
            "{batch_data}", batch_json_str)

        try:
            result = generate_json(model=model, prompt=prompt, temperature=0.1)
            condensed_dict = result.get("condensed_descriptions", {})

            for name, _ in batch:
                clean_desc = condensed_dict.get(
                    name, "\n---\n".join(needs_condensation[name]))

                final_entities.append({
                    "name": name,
                    "type": merged_entities[name]["type"],
                    "description": clean_desc,
                    "links_to": list(merged_entities[name]["links_to"])
                })

        except Exception as e:
            print(f"Error processing batch: {e}. Falling back to raw text.")
            for name, _ in batch:
                raw_text = "\n---\n".join(needs_condensation[name])
                final_entities.append({
                    "name": name,
                    "type": merged_entities[name]["type"],
                    "description": raw_text,
                    "links_to": list(merged_entities[name]["links_to"])
                })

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
        wikilinks = "\n".join(
            [f"- [[{str(link).replace(' ', '_').upper()}]]" for link in connections])
        if not wikilinks:
            wikilinks = "None explicitly stated."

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
