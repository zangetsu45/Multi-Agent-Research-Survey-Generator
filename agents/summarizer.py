"""Summarizer agent using MOYA framework"""

from moya.agents.ollama_agent import OllamaAgent
from moya.agents.base_agent import AgentConfig
from typing import Dict


class SummarizerAgent:
    """MOYA-based agent for creating structured paper summaries

    This agent analyzes individual research papers and produces
    structured summaries covering:
    - Title and authors
    - Research problem/question
    - Methodology
    - Key findings
    - Main contributions
    """

    def __init__(self, config, logger):
        """Initialize summarizer agent

        Args:
            config: Configuration object with model settings
            logger: TraceLogger instance for observability
        """
        self.config = config
        self.logger = logger

        # Create MOYA agent config
        agent_config = AgentConfig(
            agent_name="summarizer",
            agent_type="ollama",
            description="Summarizes research papers into structured format",
            system_prompt="""You are a research paper summarization expert. 
            Analyze research papers and create structured summaries with:
            1. Title and authors (if identifiable from text)
            2. Research problem/question being addressed
            3. Methodology used in the study
            4. Key findings and results
            5. Main contributions to the field
            
            Be concise but comprehensive. Focus on the core content.""",
            llm_config={
                "model_name": config.model_name,
                "base_url": config.ollama_base_url,
                "temperature": config.temperature,
            },
        )

        # Initialize MOYA Ollama agent
        self.agent = OllamaAgent(agent_config=agent_config)

        self.logger.log("init", "Summarizer", {"model": config.model_name})

    def summarize(self, paper_data: Dict) -> Dict:
        """Summarize a single research paper

        Args:
            paper_data: Dictionary with paper text and metadata

        Returns:
            Dictionary with filename and summary text
        """
        self.logger.log("start", "Summarizer", {"file": paper_data["filename"]})

        # Prepare prompt
        message = f"""
Summarize this research paper:

Filename: {paper_data['filename']}

Text:
{paper_data['text']}

Provide a structured summary with:
1. Title and authors (if identifiable)
2. Research problem/question
3. Methodology
4. Key findings
5. Main contributions
"""

        # Get response from MOYA agent
        response = self.agent.handle_message(message)

        summary = {"filename": paper_data["filename"], "summary": response}

        self.logger.log_message("Summarizer", message[:200], response[:200])
        self.logger.log("complete", "Summarizer", {"file": paper_data["filename"]})

        return summary
