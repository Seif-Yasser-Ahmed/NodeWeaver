import os


def build_obsidian_vault(graph_data: dict, vault_path: str):
    """Converts the JSON graph into linked Markdown files in the local directory."""
    print(f"Building Obsidian vault at {vault_path}...")
    os.makedirs(vault_path, exist_ok=True)

    entities = graph_data.get("entities", [])

    for entity in entities:
        # Sanitize names for file paths
        safe_name = str(entity["name"]).replace(" ", "_").replace("/", "-")
        filepath = os.path.join(vault_path, f"{safe_name}.md")

        # Generate Obsidian wikilinks
        connections = entity.get("links_to", [])
        wikilinks = "\n".join(
            [f"- [[{str(link).replace(' ', '_')}]]" for link in connections])
        if not wikilinks:
            wikilinks = "None explicitly stated."

        # Construct the Markdown file with YAML frontmatter
        markdown_content = f"""---
type: module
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

    print(f"Successfully created {len(entities)} linked notes.")
