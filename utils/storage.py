"""Storage module for paper data and results"""

import json
from pathlib import Path
from typing import Dict, List, Any


class PaperStorage:
    """Stores paper data, summaries, insights, and survey in JSON format

    This provides a simple, human-readable storage format that includes:
    - Extracted paper metadata
    - Individual paper summaries
    - Cross-paper insights
    - Final survey text
    """

    def __init__(self, storage_path: str = "output/papers_data.json"):
        self.storage_path = Path(storage_path)
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self.data = {"papers": [], "summaries": [], "insights": {}, "survey": ""}

    def add_paper(self, paper_data: Dict[str, Any]):
        """Add extracted paper data

        Args:
            paper_data: Dictionary with paper metadata (filename, pages, etc.)
        """
        self.data["papers"].append(paper_data)

    def add_summary(self, summary: Dict[str, Any]):
        """Add paper summary

        Args:
            summary: Dictionary with filename and summary text
        """
        self.data["summaries"].append(summary)

    def set_insights(self, insights: Dict[str, Any]):
        """Set cross-paper insights

        Args:
            insights: Dictionary with synthesis results
        """
        self.data["insights"] = insights

    def set_survey(self, survey: str):
        """Set final survey text

        Args:
            survey: The generated mini-survey text
        """
        self.data["survey"] = survey

    def save(self):
        """Save all data to JSON file"""
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)

    def load(self):
        """Load existing data from JSON file"""
        if self.storage_path.exists():
            with open(self.storage_path, "r", encoding="utf-8") as f:
                self.data = json.load(f)
