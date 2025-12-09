# Multi Agent Research Survey System

A multi-agent system using the MOYA framework to analyze research papers and generate mini-surveys with citations.

## Features

- **Multi-Agent Architecture**: Four specialized agents working in a pipeline
  - PDF Parser: Extracts text from research papers
  - Summarizer Agent: Creates structured summaries for each paper
  - Synthesizer Agent: Identifies cross-paper insights and research gaps
  - Survey Generator Agent: Creates mini-surveys with inline citations

- **Full Observability**: All agent activities logged to `trace.jsonl`
- **Deterministic Execution**: Fixed seed and zero temperature for reproducibility
- **MOYA Framework**: Uses Ollama (local LLM) agents for intelligent text processing

## Installation

### Prerequisites

- Python 3.8+
- Ollama installed and running (https://ollama.ai/)

### Setup

1. Install Ollama:

```bash
# Visit https://ollama.ai/ and follow installation instructions
# Then pull the required model:
ollama pull gemma2:2b
```

2. Start Ollama service (if not already running):

```bash
ollama serve
```

3. Clone or navigate to the project directory

4. Create and activate a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Create `papers/` directory and add research papers (PDFs) to it.

## Usage

### Basic Usage

Process the default 6 papers:

```bash
python main.py
```

### Advanced Options

Process more papers:

```bash
python main.py --max 10
```

Change survey word limit:

```bash
python main.py --words 1000
```

Use a different Ollama model:

```bash
python main.py --model llama2
```

View all options:

```bash
python main.py --help
```

## Project Structure

```
src/
├── main.py                 # Entry point
├── orchestrator.py         # Pipeline coordinator
├── config.py              # Configuration settings
│
├── agents/                # Agent implementations
│   ├── __init__.py
│   ├── pdf_parser.py      # PDF text extraction
│   ├── summarizer.py      # MOYA summarization agent
│   ├── synthesizer.py     # MOYA synthesis agent
│   └── survey_generator.py # MOYA survey generation agent
│
├── utils/                 # Utility modules
│   ├── __init__.py
│   ├── logger.py          # Trace logging for observability
│   └── storage.py         # JSON data persistence
│
├── papers/                # Input PDFs
│
└── output/                # Generated outputs
    ├── summaries.md      # Individual paper summaries
    ├── insights.md       # Cross-paper synthesis
    ├── survey.md         # Final mini-survey
    ├── papers_data.json   # All data and results
    └── trace.jsonl        # Execution trace
```

## Pipeline Stages

The system executes four sequential stages:

### Stage 1: PDF Parsing

- Extracts text from PDF research papers
- Handles multi-page documents
- Truncates very long papers to avoid token limits
- Logs metadata (pages, character count)

### Stage 2: Summarization

- Creates structured summaries for each paper
- Extracts: title, authors, problem, methodology, findings, contributions
- Processes papers in sequence
- Saves incrementally to avoid data loss

### Stage 3: Synthesis

- Analyzes all summaries together
- Identifies common themes and trends
- Finds complementary findings
- Highlights contradictions or debates
- Identifies research gaps
- Suggests future research directions

### Stage 4: Survey Generation

- Generates a mini-survey (≤800 words by default)
- Uses inline citations [1], [2], etc.
- Maintains academic writing style
- Includes clear structure with sections
- Adds references list at the end

## Output Files

### 1. `output/summaries.md`

Individual structured summaries for each paper analyzed, including:

- Title and authors
- Research problem/question
- Methodology
- Key findings
- Main contributions

### 2. `output/insights.md`

Cross-paper synthesis and analysis, covering:

- Common themes across papers
- Complementary findings
- Research gaps identified
- Future research directions

### 3. `output/survey.md`

The final mini-survey with inline citations [1], [2], ready to read.

### 4. `output/papers_data.json`

Complete data structure containing:

- Extracted paper metadata
- Individual paper summaries
- Cross-paper synthesis
- Final survey text

### 5. `trace.jsonl`

Full execution trace for observability. Each line is a JSON object with:

- Timestamp
- Event type (init, start, complete, message, decision, error)
- Agent name
- Event-specific data

Example trace entry:

```json
{
  "timestamp": "2025-11-12T10:30:45.123456",
  "event_type": "message",
  "agent": "Summarizer",
  "data": {
    "input": "Summarize this research paper...",
    "output": "Title: Machine Learning for..."
  }
}
```

## Configuration

Edit `config.py` to customize:

- **Model settings**: Change Ollama model, temperature, seed
- **Processing limits**: Max papers, max tokens, survey word limit
- **Paths**: Papers directory, output directory, file names
- **Ollama settings**: Base URL (default: http://localhost:11434)

Key configuration for reproducibility:

```python
model_name: str = "gemma2:2b"  # Ollama model
temperature: float = 0.0        # Deterministic outputs
seed: int = 42                  # Fixed seed
ollama_base_url: str = "http://localhost:11434"
```

## MOYA Framework Integration

This system uses MOYA's Ollama agents for local LLM processing:

```python
from moya.agents.ollama_agent import OllamaAgent
from moya.agents.base_agent import AgentConfig

# Create agent configuration
agent_config = AgentConfig(
    agent_name="summarizer",
    agent_type="ollama",
    description="Summarizes research papers",
    system_prompt="You are a research paper expert...",
    llm_config={
        "model_name": "gemma2:2b",
        "base_url": "http://localhost:11434",
        "temperature": 0.0
    }
)

# Initialize agent
agent = OllamaAgent(agent_config=agent_config)

# Use agent
response = agent.handle_message("Analyze this paper...")
```

## Observability & Debugging

All agent activities are logged to `trace.jsonl`. To analyze the trace:

```bash
# View all events
cat trace.jsonl | jq .

# Filter by agent
cat trace.jsonl | jq 'select(.agent == "Summarizer")'

# Filter by event type
cat trace.jsonl | jq 'select(.event_type == "message")'

# Count events per agent
cat trace.jsonl | jq -r .agent | sort | uniq -c
```
