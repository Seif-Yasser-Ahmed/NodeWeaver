import os
from dotenv import load_dotenv

# Load environment variables from the .env file at the project root
load_dotenv()

# Data Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DATA_DIR = os.path.join(BASE_DIR, "data", "raw")
VAULT_DIR = os.path.join(BASE_DIR, "data", "vault")

# LLM Configurations
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama")
LLM_MODEL = os.getenv("LLM_MODEL", "gemma4:31b-cloud")
INFERENCE_MODEL = os.getenv("INFERENCE_MODEL", LLM_MODEL)  # Can be overridden for inference
INGESTION_MODEL = os.getenv("INGESTION_MODEL", LLM_MODEL)  # Can be overridden for ingestion
# LiteLLM automatically looks for variables like OPENAI_API_KEY in the environment