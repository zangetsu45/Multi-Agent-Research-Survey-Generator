#!/usr/bin/env python3
"""
SE Research Co-Pilot - Main Entry Point

A multi-agent system using MOYA framework to analyze research papers
and generate mini-surveys with citations.

Usage:
    python main.py              # Process default 6 papers
    python main.py --max 10     # Process up to 10 papers
    python main.py --help       # Show help
"""

import argparse
import sys
from pathlib import Path

from config import Config
from orchestrator import ResearchOrchestrator


def validate_environment(config: Config):
    """Validate that the environment is properly set up

    Args:
        config: Configuration object

    Raises:
        SystemExit: If validation fails
    """
    # Check OpenAI API key
    # if not config.openai_api_key:
    #     print("Error: OPENAI_API_KEY not found in environment")
    #     print("Please create a .env file with: OPENAI_API_KEY=your_key_here")
    #     sys.exit(1)

    # Check papers directory
    papers_dir = Path(config.papers_dir)
    if not papers_dir.exists():
        print(f"Error: Papers directory not found: {papers_dir}")
        print("Please ensure PDFs are placed in the 'papers' directory")
        sys.exit(1)

    # Check for PDF files
    pdf_files = list(papers_dir.glob("*.pdf"))
    if len(pdf_files) == 0:
        print(f"Error: No PDF files found in {papers_dir}")
        print("Please add research papers (PDFs) to the directory")
        sys.exit(1)

    print(f"✓ Environment validated")
    print(f"✓ Found {len(pdf_files)} PDF files")
    print(f"✓ Will process {min(len(pdf_files), config.max_papers)} papers\n")


def main():
    """Main entry point for the application"""

    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description="SE Research Co-Pilot - Multi-Agent Research Paper Analysis",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                # Process default 6 papers
  python main.py --max 10       # Process up to 10 papers
  python main.py --words 1000   # Set survey max to 1000 words

The system will:
  1. Parse PDF research papers
  2. Generate summaries for each paper
  3. Synthesize cross-paper insights
  4. Create a mini-survey with citations

All operations are logged to trace.jsonl for full observability.
        """,
    )

    parser.add_argument(
        "--max", type=int, help=f"Maximum number of papers to process (default: 6)"
    )

    parser.add_argument(
        "--words", type=int, help=f"Maximum words for survey (default: 800)"
    )

    parser.add_argument(
        "--model", type=str, help="Model to use (default: qwen2.5:0.5b)"
    )

    args = parser.parse_args()

    # Load configuration
    config = Config()

    # Override config with command line arguments
    if args.max:
        config.max_papers = args.max
    if args.words:
        config.survey_max_words = args.words
    if args.model:
        config.model_name = args.model

    # Validate environment
    validate_environment(config)

    try:
        # Create orchestrator and run pipeline
        orchestrator = ResearchOrchestrator(config)
        results = orchestrator.run()

        # Success!
        print("\n✓ All stages completed successfully!")

        # Display survey preview
        survey_file = Path(results["survey_file"])
        if survey_file.exists():
            survey_text = survey_file.read_text(encoding="utf-8")
            print("\n" + "=" * 60)
            print("SURVEY PREVIEW")
            print("=" * 60)
            # Show first 500 characters
            preview = survey_text[:500]
            if len(survey_text) > 500:
                preview += "\n\n[... see full survey in output/survey.md ...]"
            print(preview)
            print()

        return 0

    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user")
        return 130

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback

        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
