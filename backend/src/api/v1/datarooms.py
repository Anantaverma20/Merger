"""
Dataroom management API endpoints.
Handles financial document datarooms for M&A analysis.
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from typing import List, Optional
from sqlmodel import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
import uuid
import os
import aiofiles
from pathlib import Path

from src.db.postgresql import get_session
from src.db import models
from loguru import logger
from pydantic import BaseModel
from fastapi_simple_rate_limiter import rate_limiter
from src.services.financial.document_processor import process_financial_document
import asyncio

router = APIRouter()

# --- Pydantic Models ---
class DataroomCreate(BaseModel):
    name: str
    description: Optional[str] = None
    report_id: Optional[uuid.UUID] = None


class DataroomResponse(BaseModel):
    id: uuid.UUID
    name: str
    description: Optional[str]
    report_id: Optional[uuid.UUID]
    document_count: int
    created_at: datetime
    updated_at: datetime


class DocumentUploadResponse(BaseModel):
    id: uuid.UUID
    filename: str
    document_type: str
    processing_status: str
    created_at: datetime


# --- Helper Functions ---
UPLOAD_DIR = Path("./uploaded_documents")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


async def save_upload_file(upload_file: UploadFile, destination: Path) -> None:
    """Save uploaded file to disk."""
    async with aiofiles.open(destination, 'wb') as out_file:
        content = await upload_file.read()
        await out_file.write(content)


async def _process_document_background(document_id: str) -> None:
    """Background task to process uploaded document."""
    try:
        # Create a new database session for background processing
        async for session in get_session():
            try:
                await process_financial_document(document_id, session)
            except Exception as e:
                logger.error(f"Background processing failed for document {document_id}: {e}")
            finally:
                await session.close()
            break  # Only need one iteration
    except Exception as e:
        logger.error(f"Failed to create session for background processing: {e}")


# --- API Endpoints ---

@router.post("/", response_model=DataroomResponse, status_code=status.HTTP_201_CREATED)
@rate_limiter(limit=30, seconds=60)
async def create_dataroom(
    dataroom: DataroomCreate,
    session: AsyncSession = Depends(get_session)
):
    """Create a new dataroom for financial documents."""
    logger.info(f"Creating new dataroom: {dataroom.name}")
    
    new_dataroom = models.Dataroom(
        name=dataroom.name,
        description=dataroom.description,
        report_id=dataroom.report_id
    )
    
    session.add(new_dataroom)
    await session.commit()
    await session.refresh(new_dataroom)
    
    logger.success(f"Dataroom created: {new_dataroom.id}")
    
    return DataroomResponse(
        id=new_dataroom.id,
        name=new_dataroom.name,
        description=new_dataroom.description,
        report_id=new_dataroom.report_id,
        document_count=0,
        created_at=new_dataroom.created_at,
        updated_at=new_dataroom.updated_at
    )


@router.get("/", response_model=List[DataroomResponse])
@rate_limiter(limit=30, seconds=60)
async def list_datarooms(
    session: AsyncSession = Depends(get_session)
):
    """List all datarooms."""
    statement = (
        select(models.Dataroom)
        .order_by(models.Dataroom.created_at.desc())
        .options(selectinload(models.Dataroom.documents))
    )
    result = await session.execute(statement)
    datarooms = result.scalars().all()
    
    return [
        DataroomResponse(
            id=dr.id,
            name=dr.name,
            description=dr.description,
            report_id=dr.report_id,
            document_count=len(dr.documents),
            created_at=dr.created_at,
            updated_at=dr.updated_at
        )
        for dr in datarooms
    ]


@router.get("/{dataroom_id}", response_model=DataroomResponse)
@rate_limiter(limit=30, seconds=60)
async def get_dataroom(
    dataroom_id: uuid.UUID,
    session: AsyncSession = Depends(get_session)
):
    """Get dataroom details."""
    statement = (
        select(models.Dataroom)
        .where(models.Dataroom.id == dataroom_id)
        .options(selectinload(models.Dataroom.documents))
    )
    result = await session.execute(statement)
    dataroom = result.scalar_one_or_none()
    
    if not dataroom:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataroom not found"
        )
    
    return DataroomResponse(
        id=dataroom.id,
        name=dataroom.name,
        description=dataroom.description,
        report_id=dataroom.report_id,
        document_count=len(dataroom.documents),
        created_at=dataroom.created_at,
        updated_at=dataroom.updated_at
    )


@router.delete("/{dataroom_id}", status_code=status.HTTP_204_NO_CONTENT)
@rate_limiter(limit=30, seconds=60)
async def delete_dataroom(
    dataroom_id: uuid.UUID,
    session: AsyncSession = Depends(get_session)
):
    """Delete a dataroom and all its documents."""
    dataroom = await session.get(models.Dataroom, dataroom_id)
    
    if not dataroom:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataroom not found"
        )
    
    await session.delete(dataroom)
    await session.commit()
    
    logger.success(f"Dataroom deleted: {dataroom_id}")


@router.post("/{dataroom_id}/upload", response_model=DocumentUploadResponse)
@rate_limiter(limit=10, seconds=60)
async def upload_document(
    dataroom_id: uuid.UUID,
    file: UploadFile = File(...),
    document_type: str = "Other",
    session: AsyncSession = Depends(get_session)
):
    """Upload a financial document to a dataroom."""
    
    # Verify dataroom exists
    dataroom = await session.get(models.Dataroom, dataroom_id)
    if not dataroom:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataroom not found"
        )
    
    # Validate file type
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are supported"
        )
    
    # Save file to disk
    file_id = uuid.uuid4()
    file_extension = Path(file.filename).suffix
    safe_filename = f"{file_id}{file_extension}"
    file_path = UPLOAD_DIR / safe_filename
    
    try:
        await save_upload_file(file, file_path)
        logger.info(f"Saved file: {file_path}")
        
        # Create database record
        document = models.FinancialDocument(
            filename=file.filename,
            document_type=document_type,
            file_path=str(file_path),
            dataroom_id=dataroom_id,
            processing_status="pending"
        )
        
        session.add(document)
        await session.commit()
        await session.refresh(document)

        logger.success(f"Document uploaded: {document.id}")

        # Trigger async background processing
        asyncio.create_task(
            _process_document_background(str(document.id))
        )

        return DocumentUploadResponse(
            id=document.id,
            filename=document.filename,
            document_type=document.document_type,
            processing_status=document.processing_status,
            created_at=document.created_at
        )
        
    except Exception as e:
        logger.error(f"Failed to upload document: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload document: {str(e)}"
        )


@router.get("/{dataroom_id}/documents")
@rate_limiter(limit=30, seconds=60)
async def list_documents(
    dataroom_id: uuid.UUID,
    session: AsyncSession = Depends(get_session)
):
    """List all documents in a dataroom."""
    statement = (
        select(models.FinancialDocument)
        .where(models.FinancialDocument.dataroom_id == dataroom_id)
        .order_by(models.FinancialDocument.created_at.desc())
    )
    result = await session.execute(statement)
    documents = result.scalars().all()
    
    return [{
        "id": doc.id,
        "filename": doc.filename,
        "document_type": doc.document_type,
        "processing_status": doc.processing_status,
        "created_at": doc.created_at
    } for doc in documents]


@router.get("/{dataroom_id}/metrics")
@rate_limiter(limit=30, seconds=60)
async def get_dataroom_metrics(
    dataroom_id: uuid.UUID,
    session: AsyncSession = Depends(get_session)
):
    """Get aggregated financial metrics from all documents in dataroom."""
    statement = (
        select(models.FinancialDocument)
        .where(models.FinancialDocument.dataroom_id == dataroom_id)
        .options(selectinload(models.FinancialDocument.metrics))
    )
    result = await session.execute(statement)
    documents = result.scalars().all()

    all_metrics = []
    for doc in documents:
        if doc.metrics:
            all_metrics.append({
                "document_id": doc.id,
                "filename": doc.filename,
                "revenue": doc.metrics.revenue,
                "ebitda": doc.metrics.ebitda,
                "total_debt": doc.metrics.total_debt,
                "debt_to_equity_ratio": doc.metrics.debt_to_equity_ratio,
                "current_ratio": doc.metrics.current_ratio,
                "roe": doc.metrics.roe
            })

    return {
        "dataroom_id": dataroom_id,
        "document_count": len(documents),
        "metrics": all_metrics
    }


@router.get("/{dataroom_id}/risk-flags")
@rate_limiter(limit=30, seconds=60)
async def get_dataroom_risk_flags(
    dataroom_id: uuid.UUID,
    session: AsyncSession = Depends(get_session)
):
    """Get all financial risk flags from documents in dataroom."""
    statement = (
        select(models.FinancialDocument)
        .where(models.FinancialDocument.dataroom_id == dataroom_id)
        .options(selectinload(models.FinancialDocument.risk_flags))
    )
    result = await session.execute(statement)
    documents = result.scalars().all()

    all_risk_flags = []
    for doc in documents:
        for flag in doc.risk_flags:
            all_risk_flags.append({
                "id": flag.id,
                "document_id": doc.id,
                "filename": doc.filename,
                "risk_type": flag.risk_type,
                "severity": flag.severity,
                "description": flag.description,
                "cited_source": flag.cited_source,
                "created_at": flag.created_at
            })

    # Sort by severity (CRITICAL first)
    severity_order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
    all_risk_flags.sort(key=lambda x: severity_order.get(x["severity"], 4))

    return {
        "dataroom_id": dataroom_id,
        "total_flags": len(all_risk_flags),
        "risk_flags": all_risk_flags
    }

