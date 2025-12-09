"""Survey generator agent using MOYA framework"""

from moya.agents.ollama_agent import OllamaAgent
from moya.agents.base_agent import AgentConfig
from typing import List, Dict


class SurveyGeneratorAgent:
    """MOYA-based agent for generating mini-surveys with citations

    This agent creates concise academic survey papers that:
    - Use inline citations [1], [2], etc.
    - Cover main themes and findings
    - Identify research gaps
    - Suggest future directions
    - Maintain academic tone
    """

    def __init__(self, config, logger):
        """Initialize survey generator agent

        Args:
            config: Configuration object with model settings
            logger: TraceLogger instance for observability
        """
        self.config = config
        self.logger = logger

        # Create MOYA agent config
        agent_config = AgentConfig(
            agent_name="survey_generator",
            agent_type="ollama",
            description="Generates mini-surveys with inline citations",
            system_prompt=f"""You are an academic survey writer. Write a {config.survey_max_words}-word mini-survey that:
- Summarizes research papers with inline citations [1], [2]
- Covers: main findings, research gaps, future directions
- Uses clear sections with headings
- Maintains academic tone""",
            llm_config={
                "model_name": config.model_name,
                "base_url": config.ollama_base_url,
                "temperature": config.temperature,
            },
        )

        # Initialize MOYA Ollama agent
        self.agent = OllamaAgent(agent_config=agent_config)

        self.logger.log("init", "SurveyGenerator", {"model": config.model_name})

    def generate_survey(self, summaries: List[Dict], insights: Dict) -> str:
        """Generate final mini-survey with citations

        Args:
            summaries: List of paper summaries
            insights: Cross-paper synthesis results

        Returns:
            The generated survey text with inline citations
        """
        self.logger.log("start", "SurveyGenerator", {})

        # Create reference list
        references = "\n".join(
            [f"[{i+1}] {s['filename']}" for i, s in enumerate(summaries)]
        )

        # Prepare summaries for context
        summaries_context = "\n\n".join(
            [f"=== Paper {i+1} ===\n{s['summary']}" for i, s in enumerate(summaries)]
        )

        message = f"""Write a mini-survey (max {self.config.survey_max_words} words) about these papers:

REFERENCES:
{references}

SUMMARIES:
{summaries_context}

INSIGHTS:
{insights['cross_paper_insights']}

Structure: Introduction, Main Findings (cite with [1], [2]), Research Gaps, Future Directions, References.
"""

        # Get response from MOYA agent
        survey = self.agent.handle_message(message)

        word_count = len(survey.split())

        self.logger.log_message("SurveyGenerator", message[:200], survey[:200])
        self.logger.log(
            "complete",
            "SurveyGenerator",
            {
                "word_count": word_count,
                "within_limit": word_count <= self.config.survey_max_words,
            },
        )

        return survey
