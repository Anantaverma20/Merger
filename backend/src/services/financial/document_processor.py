"""
Document processing orchestrator.
Coordinates the complete financial document processing pipeline.
"""

from typing import Optional
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession
from pathlib import Path
import json

from src.db import models
from src.services.financial.marker_client import convert_pdf_to_markdown
from src.services.financial.landing_ai_client import extract_financial_fields, validate_extracted_data
from src.services.financial.pathway_client import compute_financial_ratios, normalize_financial_data
from src.services.financial.finance_logic import generate_risk_flags, calculate_financial_health_score
from src.services.financial.embeddings_client import chunk_text, generate_embeddings


async def process_financial_document(
    document_id: str,
    session: AsyncSession
) -> bool:
    """
    Process a financial document through the complete pipeline.

    Pipeline steps:
    1. Convert PDF to Markdown
    2. Extract financial fields (LandingAI or text parsing)
    3. Compute financial ratios
    4. Generate risk flags
    5. Create embeddings for RAG
    6. Save all results to database

    Args:
        document_id: UUID of the document to process
        session: Database session

    Returns:
        True if successful, False otherwise
    """
    try:
        logger.info(f"Starting document processing for: {document_id}")

        # Get document from database
        document = await session.get(models.FinancialDocument, document_id)
        if not document:
            logger.error(f"Document not found: {document_id}")
            return False

        # Update status to processing
        document.processing_status = "processing"
        await session.commit()

        # Step 1: Convert PDF to Markdown
        logger.info("Step 1: Converting PDF to Markdown")
        markdown_content = await convert_pdf_to_markdown(document.file_path)
        if not markdown_content:
            document.processing_status = "failed"
            await session.commit()
            return False

        # Save markdown content
        document.markdown_content = markdown_content
        await session.commit()

        # Step 2: Extract financial fields
        logger.info("Step 2: Extracting financial fields")
        extracted_fields = await extract_financial_fields(
            pdf_path=document.file_path,
            markdown_content=markdown_content
        )

        if not extracted_fields:
            logger.warning("No financial fields extracted")
            document.processing_status = "completed_with_warnings"
            await session.commit()
            return True

        # Normalize the data
        normalized_data = normalize_financial_data(extracted_fields)

        # Step 3: Compute financial ratios
        logger.info("Step 3: Computing financial ratios")
        computed_ratios = compute_financial_ratios(normalized_data)

        # Step 4: Save financial metrics to database
        logger.info("Step 4: Saving financial metrics")
        metrics = models.FinancialMetrics(
            document_id=document.id,
            revenue=normalized_data.get("revenue"),
            ebitda=normalized_data.get("ebitda"),
            net_income=normalized_data.get("net_income"),
            total_debt=normalized_data.get("total_debt"),
            shareholders_equity=normalized_data.get("shareholders_equity"),
            operating_cash_flow=normalized_data.get("operating_cash_flow"),
            total_assets=normalized_data.get("total_assets"),
            current_assets=normalized_data.get("current_assets"),
            current_liabilities=normalized_data.get("current_liabilities"),
            gross_profit=normalized_data.get("gross_profit"),
            debt_to_equity_ratio=computed_ratios.get("debt_to_equity_ratio"),
            net_margin=computed_ratios.get("net_margin"),
            roe=computed_ratios.get("roe"),
            debt_coverage_ratio=computed_ratios.get("debt_coverage_ratio"),
            current_ratio=computed_ratios.get("current_ratio")
        )
        session.add(metrics)
        await session.commit()

        # Step 5: Generate risk flags
        logger.info("Step 5: Generating risk flags")
        risk_flags = generate_risk_flags(normalized_data, computed_ratios)

        for flag in risk_flags:
            risk_flag = models.FinancialRiskFlag(
                document_id=document.id,
                risk_type=flag["risk_type"],
                severity=flag["severity"],
                description=flag["description"],
                cited_source=flag.get("cited_source")
            )
            session.add(risk_flag)

        await session.commit()

        # Step 6: Create embeddings for RAG
        logger.info("Step 6: Creating document embeddings")
        try:
            # Chunk the markdown content
            chunks = chunk_text(markdown_content, chunk_size=1000, overlap=200)

            if chunks:
                # Extract just the content for embedding generation
                chunk_texts = [chunk["content"] for chunk in chunks]

                # Generate embeddings
                embeddings = await generate_embeddings(chunk_texts)

                # Save chunks with embeddings to database
                for chunk, embedding in zip(chunks, embeddings):
                    # Convert embedding to JSON string for storage
                    embedding_json = json.dumps(embedding)

                    doc_chunk = models.DocumentChunk(
                        document_id=document.id,
                        chunk_index=chunk["chunk_index"],
                        content=chunk["content"],
                        start_char=chunk["start_char"],
                        end_char=chunk["end_char"],
                        embedding=embedding_json
                    )
                    session.add(doc_chunk)

                await session.commit()
                logger.success(f"Saved {len(chunks)} chunks with embeddings")

        except Exception as e:
            logger.warning(f"Embeddings creation failed (non-critical): {e}")

        # Step 7: Calculate financial health score
        financial_health_score = calculate_financial_health_score(
            normalized_data,
            computed_ratios,
            risk_flags
        )

        # Update document with final status and health score
        document.processing_status = "completed"
        document.financial_health_score = financial_health_score
        await session.commit()

        logger.success(f"Document processing completed: {document_id}")
        logger.info(f"Financial Health Score: {financial_health_score}/100")
        logger.info(f"Risk Flags Generated: {len(risk_flags)}")

        return True

    except Exception as e:
        logger.error(f"Document processing failed: {e}")

        # Update document status to failed
        try:
            document = await session.get(models.FinancialDocument, document_id)
            if document:
                document.processing_status = "failed"
                await session.commit()
        except:
            pass

        return False


async def reprocess_document(
    document_id: str,
    session: AsyncSession
) -> bool:
    """
    Reprocess an existing document (useful for failed or updated documents).

    Args:
        document_id: UUID of the document
        session: Database session

    Returns:
        True if successful, False otherwise
    """
    try:
        # Delete existing metrics, risk flags, and chunks
        document = await session.get(models.FinancialDocument, document_id)
        if not document:
            return False

        # Clear old data
        if document.metrics:
            await session.delete(document.metrics)

        for flag in document.risk_flags:
            await session.delete(flag)

        for chunk in document.chunks:
            await session.delete(chunk)

        await session.commit()

        # Reprocess
        return await process_financial_document(document_id, session)

    except Exception as e:
        logger.error(f"Document reprocessing failed: {e}")
        return False
