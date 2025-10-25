"""
Marker PDF to Markdown converter client.
Converts PDF documents to markdown format for processing.
"""

from pathlib import Path
from loguru import logger
from typing import Optional
from pypdf import PdfReader


async def convert_pdf_to_markdown(pdf_path: str) -> Optional[str]:
    """
    Convert PDF to markdown using PyPDF.

    Args:
        pdf_path: Path to PDF file

    Returns:
        Markdown content as string, or None if conversion fails
    """
    try:
        logger.info(f"Converting PDF to markdown: {pdf_path}")

        reader = PdfReader(pdf_path)
        markdown_content = f"# {Path(pdf_path).stem}\n\n"

        for i, page in enumerate(reader.pages, 1):
            text = page.extract_text()
            if text.strip():
                markdown_content += f"## Page {i}\n\n{text}\n\n"

        logger.success(f"Successfully converted PDF with {len(reader.pages)} pages")
        return markdown_content

    except Exception as e:
        logger.error(f"Failed to convert PDF to markdown: {e}")
        return None

