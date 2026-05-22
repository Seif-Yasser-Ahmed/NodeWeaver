# NodeWeaver 🕸️

> **An agent-driven pipeline that transforms massive, unstructured documents into a human-readable, locally hosted Markdown knowledge graph, native to Obsidian, for highly traceable RAG.**

## Overview

Standard Retrieval-Augmented Generation (RAG) pipelines often fail on complex, highly relational documents. By blindly shredding PDFs into arbitrary 500-token chunks and storing them in a vector database, standard RAG destroys hierarchical context and struggles with multi-hop reasoning.

**NodeWeaver** takes a different approach. It deploys autonomous LLM extraction agents to actively read, map, and synthesize unstructured documents into an explicit knowledge graph of Markdown files.

During inference, instead of guessing based on vector proximity, the query engine physically traverses the hard-coded `[[wikilinks]]` between nodes, pulling a complete web of context into the LLM. The result? **Zero lost context, verifiable citations, and deterministic reasoning.**

## Key Features

* **Human-Verifiable Knowledge:** Your database is just a local folder of `.md` files. Open it in [Obsidian](https://obsidian.md/) to visually inspect, edit, and verify the exact graph the AI built.
* **Deterministic Graph Traversal:** Inference relies on explicit, hard-coded markdown links rather than black-box mathematical similarity.
* **Dual-Model Architecture Optimization:** Uses cost-effective, fast models for the high-volume map-reduce extraction phase, and flagship models for deep reasoning during inference.
* **Data Sovereignty:** No proprietary databases or SaaS lock-in. Your intellectual property remains entirely on your local machine as plain text.

---

## Architecture

NodeWeaver is split into two distinct operational phases:

### 1. Ingestion Phase (Map-Reduce GraphRAG)

1. **Chunk:** Reads massive PDFs and splits them into overlapping semantic chunks.
2. **Extract (Map):** A lightweight LLM extracts entities, descriptions, and relationships into strict JSON.
3. **Merge (Reduce):** Consolidates duplicate entities and merges their contextual connections.
4. **Write:** Outputs a fully linked Markdown graph directly into your local Obsidian Vault.

### 2. Inference Phase (Graph-Crawling)

1. **Entry Point:** Matches the user's query to relevant starting nodes in the vault.
2. **Traverse:** Recursively reads the entry Markdown files and follows their `[[wikilinks]]` to fetch all dependent context up to a specified depth.
3. **Generate:** A flagship LLM generates a precise, traceable answer citing the exact local files it traversed.

---

## Project Structure

```text
NodeWeaver/
│
├── data/
│   ├── raw/                  # Drop your massive PDFs and unstructured text here
│   └── vault/                # The generated Obsidian Markdown graph outputs here
│
├── src/
│   ├── ingestion/            # Pipeline for parsing and graph building
│   │   ├── text_extractor.py # PDF chunking and parsing via PyMuPDF
│   │   └── vault_builder.py  # Map-Reduce logic and Markdown file generation
│   │
│   ├── inference/            # Pipeline for querying the graph
│   │   └── query_engine.py   # Entry node detection and recursive graph traversal
│   │
│   ├── llm/                  # Universal AI gateway
│   │   ├── client.py         # LiteLLM wrapper for cross-provider routing
│   │   └── prompts.py        # System prompts for extraction and inference
│   │
│   ├── config.py             # Environment variables and path management
│   └── runner.py             # CLI entry point for the application
│
├── .env                      # API keys and model configurations
├── requirements.txt
└── README.md

```

---

## Getting Started

### Prerequisites

* Python 3.9+
* [Obsidian](https://obsidian.md/) (Optional, but highly recommended for visualizing the output `data/vault/` folder).

### 1. Installation

Clone the repository and install the required dependencies:

```bash
git clone https://github.com/yourusername/NodeWeaver.git
cd NodeWeaver
pip install -r requirements.txt

```

*(Core dependencies include `litellm` for universal LLM routing, `PyMuPDF` for fast document parsing, and `python-dotenv` for configuration).*

### 2. Configuration

Copy the example environment file or create a new `.env` file at the root of the project:

```bash
# .env

# LLM Provider API Keys (LiteLLM will auto-detect these)
OPENAI_API_KEY="sk-..."
ANTHROPIC_API_KEY="sk-ant-..."

# Pipeline Optimization
# Use a fast, cheap model for the massive volume of chunk extraction
LLM_PROVIDER="openai"
INGESTION_MODEL="gpt-4o-mini"

# Use a heavy reasoning model to traverse the graph and answer questions
INFERENCE_MODEL="anthropic/claude-3-5-sonnet-20241022" 

```

---

## Usage

NodeWeaver is operated via the command-line interface in `src/runner.py`.

### Building the Graph (Ingestion)

Place your target document (e.g., `manual.pdf`) into the `data/raw/` directory, then run:

```bash
python src/runner.py ingest manual.pdf

```

*The pipeline will extract the text, build the JSON relationships, and populate `data/vault/` with interconnected `.md` files.*

### Querying the Graph (Inference)

Once your vault is built, ask complex, multi-hop questions by passing a query string:

```bash
python src/runner.py query "How does the authentication module interact with the database constraints?"

```

*The engine will locate the relevant markdown nodes, traverse their physical links to gather surrounding context, and generate a highly accurate response.*

---

## Contributing

Contributions are welcome! If you want to add support for hybrid vector-search entry points, or integrate directly with Obsidian community plugins, please open an issue or submit a pull request.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
