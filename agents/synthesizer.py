"""Synthesizer agent for cross-paper analysis using MOYA framework"""

from moya.agents.ollama_agent import OllamaAgent
from moya.agents.base_agent import AgentConfig
from typing import List, Dict


class SynthesizerAgent:
    """MOYA-based agent for finding cross-paper insights and research gaps

    This agent analyzes multiple paper summaries to identify:
    - Common themes and trends
    - Complementary findings across papers
    - Contradictions or debates
    - Research gaps
    - Future research directions
    """

    def __init__(self, config, logger):
        """Initialize synthesizer agent

        Args:
            config: Configuration object with model settings
            logger: TraceLogger instance for observability
        """
        self.config = config
        self.logger = logger

        # Create MOYA agent config
        agent_config = AgentConfig(
            agent_name="synthesizer",
            agent_type="ollama",
            description="Synthesizes insights across multiple research papers",
            system_prompt="""You are a research synthesis expert. 
            Analyze multiple paper summaries to identify:
            1. Common themes and trends across the literature
            2. How different findings complement each other
            3. Any contradictions or debates in the field
            4. Research gaps that haven't been addressed
            5. Promising future research directions
            
            Be analytical and identify meaningful connections between different works.
            Focus on synthesis, not just summarization.""",
            llm_config={
                "model_name": config.model_name,
                "base_url": config.ollama_base_url,
                "temperature": config.temperature,
            },
        )

        # Initialize MOYA Ollama agent
        self.agent = OllamaAgent(agent_config=agent_config)

        self.logger.log("init", "Synthesizer", {"model": config.model_name})

    def synthesize(self, summaries: List[Dict]) -> Dict:
        """Synthesize insights across multiple paper summaries

        Args:
            summaries: List of summary dictionaries

        Returns:
            Dictionary with synthesis results
        """
        self.logger.log("start", "Synthesizer", {"num_papers": len(summaries)})

        # Prepare summaries text
        summaries_text = "\n\n".join(
            [
                f"=== Paper {i+1}: {s['filename']} ===\n{s['summary']}"
                for i, s in enumerate(summaries)
            ]
        )

        message = f"""
Analyze these {len(summaries)} research paper summaries and identify:

{summaries_text}

Provide a comprehensive synthesis that includes:
1. Common themes and trends across papers
2. How findings complement each other
3. Any contradictions or debates
4. Research gaps not yet addressed
5. Promising future research directions
"""

        # Get response from MOYA agent
        response = self.agent.handle_message(message)

        insights = {"num_papers": len(summaries), "cross_paper_insights": response}

        self.logger.log_message("Synthesizer", message[:200], response[:200])
        self.logger.log("complete", "Synthesizer", {"num_papers": len(summaries)})

        return insights
