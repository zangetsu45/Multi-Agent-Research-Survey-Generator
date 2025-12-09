"""Orchestrator for coordinating the multi-agent research analysis pipeline"""

from pathlib import Path
from typing import List, Dict

from config import Config
from utils.logger import TraceLogger
from utils.storage import PaperStorage
from agents.pdf_parser import PDFParser
from agents.summarizer import SummarizerAgent
from agents.synthesizer import SynthesizerAgent
from agents.survey_generator import SurveyGeneratorAgent


class ResearchOrchestrator:
    """Coordinates the multi-agent pipeline for research paper analysis

    Pipeline stages:
    1. PDF Parsing: Extract text from research papers
    2. Summarization: Individual paper summaries (parallel processing)
    3. Synthesis: Cross-paper analysis and insights
    4. Survey Generation: Create mini-survey with citations

    All stages are logged to trace.jsonl for full observability.
    """

    def __init__(self, config: Config):
        """Initialize orchestrator with config and all agents

        Args:
            config: Configuration object with all settings
        """
        self.config = config

        # Initialize logger
        self.logger = TraceLogger(config.trace_file)
        self.logger.log(
            "config",
            "Orchestrator",
            {
                "model": config.model_name,
                "temperature": config.temperature,
                "seed": config.seed,
                "max_papers": config.max_papers,
                "survey_max_words": config.survey_max_words,
            },
        )

        # Initialize storage
        self.storage = PaperStorage(config.storage_file)

        # Initialize all agents
        self.pdf_parser = PDFParser(self.logger)
        self.summarizer = SummarizerAgent(config, self.logger)
        self.synthesizer = SynthesizerAgent(config, self.logger)
        self.survey_generator = SurveyGeneratorAgent(config, self.logger)

        self.logger.log(
            "init",
            "Orchestrator",
            {"agents": ["PDFParser", "Summarizer", "Synthesizer", "SurveyGenerator"]},
        )

    def get_pdf_files(self) -> List[str]:
        """Get list of PDF files to process

        Returns:
            List of PDF file paths
        """
        papers_dir = Path(self.config.papers_dir)
        if not papers_dir.exists():
            raise FileNotFoundError(f"Papers directory not found: {papers_dir}")

        # Get all PDF files
        pdf_files = sorted(papers_dir.glob("*.pdf"))

        # Limit to max_papers
        pdf_files = pdf_files[: self.config.max_papers]

        self.logger.log(
            "decision",
            "Orchestrator",
            {
                "decision": f"Selected {len(pdf_files)} PDFs to process",
                "files": [p.name for p in pdf_files],
            },
        )

        return [str(p) for p in pdf_files]

    def stage1_parse_pdfs(self, pdf_paths: List[str]) -> List[Dict]:
        """Stage 1: Parse PDF files and extract text

        Args:
            pdf_paths: List of paths to PDF files

        Returns:
            List of paper data dictionaries
        """
        self.logger.log(
            "start",
            "Orchestrator",
            {"stage": "1_parse_pdfs", "num_files": len(pdf_paths)},
        )

        papers = []
        for pdf_path in pdf_paths:
            paper_data = self.pdf_parser.extract_text(pdf_path)
            if paper_data:
                papers.append(paper_data)
                self.storage.add_paper(
                    {
                        "filename": paper_data["filename"],
                        "pages": paper_data["pages"],
                        "char_count": paper_data["char_count"],
                    }
                )

        self.logger.log(
            "complete",
            "Orchestrator",
            {
                "stage": "1_parse_pdfs",
                "parsed": len(papers),
                "failed": len(pdf_paths) - len(papers),
            },
        )

        return papers

    def stage2_summarize(self, papers: List[Dict]) -> List[Dict]:
        """Stage 2: Generate summaries for each paper

        Args:
            papers: List of paper data with extracted text

        Returns:
            List of summary dictionaries
        """
        self.logger.log(
            "start", "Orchestrator", {"stage": "2_summarize", "num_papers": len(papers)}
        )

        summaries = []
        for i, paper in enumerate(papers):
            print(f"Summarizing paper {i+1}/{len(papers)}: {paper['filename']}")
            summary = self.summarizer.summarize(paper)
            summaries.append(summary)
            self.storage.add_summary(summary)

            # Save incrementally
            self.storage.save()

        # Save all summaries to separate file for easy access
        summaries_file = Path(self.config.output_dir) / "summaries.md"
        summaries_text = self._format_summaries(summaries)
        summaries_file.write_text(summaries_text, encoding="utf-8")

        self.logger.log(
            "complete",
            "Orchestrator",
            {
                "stage": "2_summarize",
                "summaries_created": len(summaries),
                "output_file": str(summaries_file),
            },
        )

        return summaries

    def stage3_synthesize(self, summaries: List[Dict]) -> Dict:
        """Stage 3: Synthesize insights across papers

        Args:
            summaries: List of paper summaries

        Returns:
            Dictionary with cross-paper insights
        """
        self.logger.log("start", "Orchestrator", {"stage": "3_synthesize"})

        print(f"Synthesizing insights across {len(summaries)} papers...")
        insights = self.synthesizer.synthesize(summaries)
        self.storage.set_insights(insights)
        self.storage.save()

        # Save insights to separate file for easy access
        insights_file = Path(self.config.output_dir) / "insights.md"
        insights_text = self._format_insights(insights)
        insights_file.write_text(insights_text, encoding="utf-8")

        self.logger.log(
            "complete",
            "Orchestrator",
            {"stage": "3_synthesize", "output_file": str(insights_file)},
        )

        return insights

    def stage4_generate_survey(self, summaries: List[Dict], insights: Dict) -> str:
        """Stage 4: Generate final mini-survey with citations

        Args:
            summaries: List of paper summaries
            insights: Cross-paper synthesis results

        Returns:
            Generated survey text
        """
        self.logger.log("start", "Orchestrator", {"stage": "4_generate_survey"})

        print("Generating mini-survey...")
        survey = self.survey_generator.generate_survey(summaries, insights)
        self.storage.set_survey(survey)
        self.storage.save()

        # Also save survey to separate file for easy access
        survey_file = Path(self.config.output_dir) / "survey.md"
        survey_file.write_text(survey, encoding="utf-8")

        self.logger.log(
            "complete",
            "Orchestrator",
            {
                "stage": "4_generate_survey",
                "word_count": len(survey.split()),
                "output_file": str(survey_file),
            },
        )

        return survey

    def _format_summaries(self, summaries: List[Dict]) -> str:
        """Format summaries into readable text

        Args:
            summaries: List of summary dictionaries

        Returns:
            Formatted text with all summaries
        """
        text = "# Individual Paper Summaries\n\n"
        text += "=" * 70 + "\n\n"

        for i, summary in enumerate(summaries, 1):
            text += f"## Paper {i}: {summary['filename']}\n\n"
            text += summary["summary"]
            text += "\n\n" + "=" * 70 + "\n\n"

        return text

    def _format_insights(self, insights: Dict) -> str:
        """Format insights into readable text

        Args:
            insights: Dictionary with synthesis results

        Returns:
            Formatted text with cross-paper insights
        """
        text = "# Cross-Paper Insights and Synthesis\n\n"
        text += "=" * 70 + "\n\n"
        text += f"**Number of Papers Analyzed**: {insights.get('num_papers', 0)}\n\n"
        text += insights.get("cross_paper_insights", "")
        text += "\n"

        return text

    def run(self) -> Dict:
        """Execute the complete pipeline

        Returns:
            Dictionary with all results
        """
        self.logger.log("start", "Orchestrator", {"pipeline": "full"})

        print("\n" + "=" * 60)
        print("SE Research Co-Pilot - Multi-Agent Analysis Pipeline")
        print("=" * 60 + "\n")

        # Stage 1: Parse PDFs
        print("Stage 1: Parsing PDF files...")
        pdf_paths = self.get_pdf_files()
        papers = self.stage1_parse_pdfs(pdf_paths)
        print(f"✓ Parsed {len(papers)} papers\n")

        if len(papers) == 0:
            raise ValueError("No papers were successfully parsed")

        # Stage 2: Summarize
        print("Stage 2: Generating summaries...")
        summaries = self.stage2_summarize(papers)
        print(f"✓ Created {len(summaries)} summaries\n")

        # Stage 3: Synthesize
        print("Stage 3: Synthesizing insights...")
        insights = self.stage3_synthesize(summaries)
        print("✓ Cross-paper analysis complete\n")

        # Stage 4: Generate survey
        print("Stage 4: Generating mini-survey...")
        survey = self.stage4_generate_survey(summaries, insights)
        word_count = len(survey.split())
        print(f"✓ Survey generated ({word_count} words)\n")

        # Final results
        results = {
            "papers_processed": len(papers),
            "summaries_created": len(summaries),
            "survey_word_count": word_count,
            "within_limit": word_count <= self.config.survey_max_words,
            "storage_file": self.config.storage_file,
            "trace_file": self.config.trace_file,
            "summaries_file": f"{self.config.output_dir}/summaries.md",
            "insights_file": f"{self.config.output_dir}/insights.md",
            "survey_file": f"{self.config.output_dir}/survey.md",
        }

        self.logger.log(
            "complete", "Orchestrator", {"pipeline": "full", "results": results}
        )

        print("=" * 60)
        print("Pipeline Complete!")
        print("=" * 60)
        print(f"\nResults:")
        print(f"  Papers processed: {results['papers_processed']}")
        print(
            f"  Survey word count: {results['survey_word_count']} / {self.config.survey_max_words}"
        )
        print(f"  Within limit: {'Yes' if results['within_limit'] else 'No'}")
        print(f"\nOutputs:")
        print(f"  Summaries: {results['summaries_file']}")
        print(f"  Insights: {results['insights_file']}")
        print(f"  Survey: {results['survey_file']}")
        print(f"  Data: {results['storage_file']}")
        print(f"  Trace: {results['trace_file']}")
        print()

        return results
