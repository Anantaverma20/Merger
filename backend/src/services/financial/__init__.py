"""
Financial services for document processing and analysis.
Integrated from Diligent repository.
"""

from .marker_client import convert_pdf_to_markdown
from .landing_ai_client import extract_financial_fields
from .pathway_client import compute_financial_ratios
from .embeddings_client import generate_embeddings, chunk_text
from .finance_logic import generate_risk_flags

__all__ = [
    "convert_pdf_to_markdown",
    "extract_financial_fields",
    "compute_financial_ratios",
    "generate_embeddings",
    "chunk_text",
    "generate_risk_flags",
]

