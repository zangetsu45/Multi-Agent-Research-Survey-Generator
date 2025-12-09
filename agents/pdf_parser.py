"""PDF Parser for extracting text from research papers"""

import PyPDF2
from pathlib import Path
from typing import Dict, Optional


class PDFParser:
    """Extracts text from PDF files

    This is not a MOYA agent - just a utility for PDF text extraction.
    It processes PDFs and returns structured data with the text content.
    """

    def __init__(self, logger):
        """Initialize PDF parser

        Args:
            logger: TraceLogger instance for observability
        """
        self.logger = logger

    def extract_text(self, pdf_path: str, max_chars: int = 15000) -> Optional[Dict]:
        """Extract text from a PDF file

        Args:
            pdf_path: Path to the PDF file
            max_chars: Maximum characters to extract (to avoid token limits)

        Returns:
            Dictionary with filename, text, page count, and char count
            or None if extraction fails
        """
        self.logger.log("start", "PDFParser", {"file": pdf_path})

        try:
            with open(pdf_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                text = ""

                # Extract text from all pages
                for page in reader.pages:
                    text += page.extract_text() + "\n"

                # Truncate to avoid token limits
                if len(text) > max_chars:
                    text = text[:max_chars] + "\n[... truncated for token limits ...]"

                result = {
                    "filename": Path(pdf_path).name,
                    "full_path": pdf_path,
                    "text": text,
                    "pages": len(reader.pages),
                    "char_count": len(text),
                }

                self.logger.log(
                    "complete",
                    "PDFParser",
                    {
                        "file": result["filename"],
                        "pages": result["pages"],
                        "chars": result["char_count"],
                    },
                )

                return result

        except Exception as e:
            self.logger.log("error", "PDFParser", {"file": pdf_path, "error": str(e)})
            return None
