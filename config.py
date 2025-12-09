import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    """Configuration for the SE Research Co-Pilot system

    All settings are designed for reproducibility:
    - Fixed seed for deterministic outputs
    - Zero temperature for consistent results
    - All settings logged in trace.jsonl
    """

    # Model settings for reproducibility
    model_name: str = "gemma3:1b"  # Ollama model
    temperature: float = 0.0  # Deterministic outputs
    seed: int = 42  # Fixed seed
    max_tokens: int = 2000  # Max tokens per response

    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")

    # Ollama settings
    ollama_base_url: str = "http://localhost:11434"  # Default Ollama URL

    # Paths
    papers_dir: str = "papers"
    output_dir: str = "output"
    trace_file: str = "trace.jsonl"
    storage_file: str = "output/papers_data.json"

    # Processing limits
    max_papers: int = 6  # Number of papers to process
    survey_max_words: int = 800  # Survey word limit
