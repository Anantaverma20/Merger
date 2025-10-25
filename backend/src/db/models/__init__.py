from __future__ import annotations
import enum
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone 
import uuid 
from sqlmodel import Field, SQLModel, Relationship as SQLModelRelationship
from sqlalchemy.orm import relationship
from sqlalchemy import Column, DateTime, func, TEXT, JSON, ForeignKey # Import ForeignKey
from sqlalchemy.dialects.postgresql import UUID

from loguru import logger

# --- Enums ---
class ReportStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class ClashSeverity(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"

# --- Database Table Models ---

class User(SQLModel, table=True):
    __tablename__ = 'user'
    id: Optional[int] = Field(default=None, primary_key=True)
    full_name: Optional[str] = Field(default=None)
    email: str = Field(unique=True, index=True)
    hashed_password: Optional[str] = Field(default=None, nullable=True)
    is_active: bool = Field(default=True)
    is_superuser: bool = Field(default=False)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), sa_column=Column(DateTime(timezone=True), server_default=func.now(), nullable=False))
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc), 
        sa_column=Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    )
    
    reports: List["Report"] = SQLModelRelationship(sa_relationship=relationship("Report", back_populates="user"))

class Report(SQLModel, table=True):
    __tablename__ = 'report'
    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        sa_column=Column(
            UUID(as_uuid=True),
            primary_key=True,
            index=True,
            nullable=False
        )
    )
    title: str = Field(index=True, default="Untitled Report")
    acquirer_brand: Optional[str] = Field(default=None)
    target_brand: Optional[str] = Field(default=None)
    status: ReportStatus = Field(default=ReportStatus.DRAFT, sa_column=Column(TEXT, nullable=False))
    extracted_file_context: Optional[str] = Field(default=None, sa_column=Column(TEXT))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), sa_column=Column(DateTime(timezone=True), server_default=func.now(), nullable=False))
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    )
    user_id: Optional[int] = Field(default=None, foreign_key="user.id", nullable=True)

    user: Optional["User"] = SQLModelRelationship(sa_relationship=relationship("User", back_populates="reports"))
    analysis: Optional["ReportAnalysis"] = SQLModelRelationship(sa_relationship=relationship("ReportAnalysis", back_populates="report", uselist=False, cascade="all, delete-orphan"))
    culture_clashes: List["CultureClash"] = SQLModelRelationship(sa_relationship=relationship("CultureClash", back_populates="report", cascade="all, delete-orphan"))
    untapped_growths: List["UntappedGrowth"] = SQLModelRelationship(sa_relationship=relationship("UntappedGrowth", back_populates="report", cascade="all, delete-orphan"))

class ReportAnalysis(SQLModel, table=True):
    __tablename__ = 'reportanalysis'
    id: Optional[int] = Field(default=None, primary_key=True)
    cultural_compatibility_score: float = Field(index=True)
    affinity_overlap_score: float
    brand_archetype_summary: Optional[str] = Field(default=None, sa_column=Column(TEXT))
    strategic_summary: Optional[str] = Field(default=None, sa_column=Column(TEXT))
    report_id: uuid.UUID = Field(sa_column=Column(UUID(as_uuid=True), ForeignKey("report.id")))
    
    # --- ADDED THIS FIELD ---
    persona_expansion_summary: Optional[str] = Field(default=None, sa_column=Column(TEXT))
    
    search_sources: Optional[List[Dict[str, Any]]] = Field(default=None, sa_column=Column(JSON))
    acquirer_sources: Optional[List[Dict[str, Any]]] = Field(default=None, sa_column=Column(JSON))
    target_sources: Optional[List[Dict[str, Any]]] = Field(default=None, sa_column=Column(JSON))

    # Corporate culture fields
    acquirer_corporate_profile: Optional[str] = Field(default=None, sa_column=Column(TEXT))
    target_corporate_profile: Optional[str] = Field(default=None, sa_column=Column(TEXT))
    corporate_ethos_summary: Optional[str] = Field(default=None, sa_column=Column(TEXT))
    acquirer_culture_sources: Optional[List[Dict[str, Any]]] = Field(default=None, sa_column=Column(JSON))
    target_culture_sources: Optional[List[Dict[str, Any]]] = Field(default=None, sa_column=Column(JSON))
    
    # Financial analysis fields
    acquirer_financial_profile: Optional[str] = Field(default=None, sa_column=Column(TEXT))
    target_financial_profile: Optional[str] = Field(default=None, sa_column=Column(TEXT))
    financial_synthesis: Optional[str] = Field(default=None, sa_column=Column(TEXT))
    acquirer_financial_sources: Optional[List[Dict[str, Any]]] = Field(default=None, sa_column=Column(JSON))
    target_financial_sources: Optional[List[Dict[str, Any]]] = Field(default=None, sa_column=Column(JSON))

    report: "Report" = SQLModelRelationship(sa_relationship=relationship("Report", back_populates="analysis"))

class CultureClash(SQLModel, table=True):
    __tablename__ = 'cultureclash'
    id: Optional[int] = Field(default=None, primary_key=True)
    topic: str = Field(index=True)
    description: str = Field(sa_column=Column(TEXT))
    severity: ClashSeverity = Field(sa_column=Column(TEXT, nullable=False))
    report_id: uuid.UUID = Field(sa_column=Column(UUID(as_uuid=True), ForeignKey("report.id")))
    
    report: "Report" = SQLModelRelationship(sa_relationship=relationship("Report", back_populates="culture_clashes"))

class UntappedGrowth(SQLModel, table=True):
    __tablename__ = 'untappedgrowth'
    id: Optional[int] = Field(default=None, primary_key=True)
    description: str = Field(sa_column=Column(TEXT))
    potential_impact_score: int
    report_id: uuid.UUID = Field(sa_column=Column(UUID(as_uuid=True), ForeignKey("report.id")))
    
    report: "Report" = SQLModelRelationship(sa_relationship=relationship("Report", back_populates="untapped_growths"))


# --- Financial Document Models (Diligent Integration) ---

class Dataroom(SQLModel, table=True):
    __tablename__ = 'dataroom'
    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        sa_column=Column(UUID(as_uuid=True), primary_key=True, index=True, nullable=False)
    )
    name: str = Field(index=True)
    description: Optional[str] = Field(default=None, sa_column=Column(TEXT))
    report_id: Optional[uuid.UUID] = Field(
        default=None,
        sa_column=Column(UUID(as_uuid=True), ForeignKey("report.id"), nullable=True)
    )
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    )
    
    report: Optional["Report"] = SQLModelRelationship(sa_relationship=relationship("Report"))
    documents: List["FinancialDocument"] = SQLModelRelationship(
        sa_relationship=relationship("FinancialDocument", back_populates="dataroom", cascade="all, delete-orphan")
    )


class DocumentType(str, enum.Enum):
    TEN_Q = "10-Q"
    TEN_K = "10-K"
    CIM = "CIM"
    CONTRACT = "Contract"
    OTHER = "Other"


class FinancialDocument(SQLModel, table=True):
    __tablename__ = 'financialdocument'
    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        sa_column=Column(UUID(as_uuid=True), primary_key=True, index=True, nullable=False)
    )
    filename: str = Field(index=True)
    document_type: DocumentType = Field(sa_column=Column(TEXT, nullable=False))
    file_path: str = Field(sa_column=Column(TEXT))
    dataroom_id: uuid.UUID = Field(sa_column=Column(UUID(as_uuid=True), ForeignKey("dataroom.id")))
    markdown_content: Optional[str] = Field(default=None, sa_column=Column(TEXT))
    extracted_data: Optional[str] = Field(default=None, sa_column=Column(TEXT))  # JSON string
    processing_status: str = Field(default="pending", sa_column=Column(TEXT))  # pending, processing, completed, failed
    financial_health_score: Optional[float] = Field(default=None)  # 0-100 score
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    )
    
    dataroom: "Dataroom" = SQLModelRelationship(sa_relationship=relationship("Dataroom", back_populates="documents"))
    metrics: Optional["FinancialMetrics"] = SQLModelRelationship(
        sa_relationship=relationship("FinancialMetrics", back_populates="document", uselist=False, cascade="all, delete-orphan")
    )
    chunks: List["DocumentChunk"] = SQLModelRelationship(
        sa_relationship=relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")
    )
    risk_flags: List["FinancialRiskFlag"] = SQLModelRelationship(
        sa_relationship=relationship("FinancialRiskFlag", back_populates="document", cascade="all, delete-orphan")
    )


class FinancialMetrics(SQLModel, table=True):
    __tablename__ = 'financialmetrics'
    id: Optional[int] = Field(default=None, primary_key=True)
    document_id: uuid.UUID = Field(sa_column=Column(UUID(as_uuid=True), ForeignKey("financialdocument.id")))

    # Extracted Fields (Key financial data from ADE)
    revenue: Optional[float] = None
    ebitda: Optional[float] = None
    net_income: Optional[float] = None
    gross_profit: Optional[float] = None
    total_debt: Optional[float] = None
    shareholders_equity: Optional[float] = None
    operating_cash_flow: Optional[float] = None
    total_assets: Optional[float] = None
    current_assets: Optional[float] = None
    current_liabilities: Optional[float] = None

    # Computed Ratios
    debt_to_equity_ratio: Optional[float] = None
    net_margin: Optional[float] = None
    roe: Optional[float] = None
    debt_coverage_ratio: Optional[float] = None
    current_ratio: Optional[float] = None
    
    computed_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    )
    
    document: "FinancialDocument" = SQLModelRelationship(sa_relationship=relationship("FinancialDocument", back_populates="metrics"))


class DocumentChunk(SQLModel, table=True):
    __tablename__ = 'documentchunk'
    id: Optional[int] = Field(default=None, primary_key=True)
    document_id: uuid.UUID = Field(sa_column=Column(UUID(as_uuid=True), ForeignKey("financialdocument.id")))
    chunk_index: int
    content: str = Field(sa_column=Column(TEXT))
    start_char: Optional[int] = None
    end_char: Optional[int] = None
    embedding: Optional[str] = Field(default=None, sa_column=Column(TEXT))  # JSON array

    document: "FinancialDocument" = SQLModelRelationship(sa_relationship=relationship("FinancialDocument", back_populates="chunks"))


class RiskSeverity(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class FinancialRiskFlag(SQLModel, table=True):
    __tablename__ = 'financialriskflag'
    id: Optional[int] = Field(default=None, primary_key=True)
    document_id: uuid.UUID = Field(sa_column=Column(UUID(as_uuid=True), ForeignKey("financialdocument.id")))
    risk_type: str = Field(index=True)  # "High Leverage", "Low Liquidity", etc.
    severity: RiskSeverity = Field(sa_column=Column(TEXT, nullable=False))
    description: str = Field(sa_column=Column(TEXT))
    cited_source: Optional[str] = Field(default=None, sa_column=Column(TEXT))  # "Chunk 5"
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    )
    
    document: "FinancialDocument" = SQLModelRelationship(sa_relationship=relationship("FinancialDocument", back_populates="risk_flags"))


# --- API Schemas ---
class ReportAnalysisRead(SQLModel):
    id: Optional[int]
    cultural_compatibility_score: float
    affinity_overlap_score: float
    brand_archetype_summary: Optional[str]
    strategic_summary: Optional[str]
    report_id: uuid.UUID
    
    # --- ADDED THIS FIELD ---
    persona_expansion_summary: Optional[str]
    
    search_sources: Optional[List[Dict[str, Any]]]
    acquirer_sources: Optional[List[Dict[str, Any]]]
    target_sources: Optional[List[Dict[str, Any]]]
    acquirer_corporate_profile: Optional[str]
    target_corporate_profile: Optional[str]
    corporate_ethos_summary: Optional[str]
    acquirer_culture_sources: Optional[List[Dict[str, Any]]]
    target_culture_sources: Optional[List[Dict[str, Any]]]
    acquirer_financial_profile: Optional[str]
    target_financial_profile: Optional[str]
    financial_synthesis: Optional[str]
    acquirer_financial_sources: Optional[List[Dict[str, Any]]]
    target_financial_sources: Optional[List[Dict[str, Any]]]

class CultureClashRead(SQLModel):
    id: Optional[int]
    topic: str
    description: str
    severity: ClashSeverity
    report_id: uuid.UUID

class UntappedGrowthRead(SQLModel):
    id: Optional[int]
    description: str
    potential_impact_score: int
    report_id: uuid.UUID

class ReportCreate(SQLModel):
    title: str
    acquirer_brand: str
    target_brand: str

class ReportRead(SQLModel):
    id: uuid.UUID
    title: str
    acquirer_brand: Optional[str]
    target_brand: Optional[str]
    status: ReportStatus
    created_at: datetime
    updated_at: datetime
    user_id: Optional[int]
    analysis: Optional[ReportAnalysisRead] = None
    culture_clashes: List[CultureClashRead] = []
    untapped_growths: List[UntappedGrowthRead] = []

def rebuild_all_models():
    """
    This function forces the resolution of all forward-looking type hints
    in SQLModel and Pydantic models.
    """
    logger.info("Rebuilding all model forward references...")
    User.model_rebuild()
    ReportAnalysis.model_rebuild()
    CultureClash.model_rebuild()
    UntappedGrowth.model_rebuild()
    Report.model_rebuild()
    
    # Financial models
    Dataroom.model_rebuild()
    FinancialDocument.model_rebuild()
    FinancialMetrics.model_rebuild()
    DocumentChunk.model_rebuild()
    FinancialRiskFlag.model_rebuild()

    ReportCreate.model_rebuild()
    ReportAnalysisRead.model_rebuild()
    CultureClashRead.model_rebuild()
    UntappedGrowthRead.model_rebuild()
    ReportRead.model_rebuild()
    logger.success("Model forward references rebuilt successfully.")

__all__ = [
    "User", "Report", "ReportAnalysis", "CultureClash", "UntappedGrowth",
    "ReportStatus", "ClashSeverity",
    "Dataroom", "FinancialDocument", "DocumentType", "FinancialMetrics",
    "DocumentChunk", "FinancialRiskFlag", "RiskSeverity",
    "ReportCreate", "ReportRead",
    "ReportAnalysisRead", "CultureClashRead", "UntappedGrowthRead",
    "rebuild_all_models"
]
