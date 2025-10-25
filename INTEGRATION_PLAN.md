# DealWitIt + Diligent Integration Plan

## 🎯 Vision: Complete M&A Due Diligence Platform

**Current State:**
- **DealWitIt**: Cultural compatibility analysis (Qloo Taste AI)
- **Diligent**: Financial document analysis (LandingAI ADE)

**Integrated State:**
- **Unified Platform**: Cultural + Financial due diligence in one place
- **Comprehensive Reports**: Both cultural fit AND financial viability
- **Single Dashboard**: One place to analyze all aspects of an acquisition

---

## 📋 Feature Integration Matrix

| Feature Category | Current (DealWitIt) | Adding (Diligent) | Integrated Benefit |
|------------------|---------------------|-------------------|-------------------|
| **Data Analysis** | Cultural taste data | Financial documents | Complete picture |
| **Report Types** | Cultural compatibility | Financial analysis | Multi-dimensional DD |
| **Search** | Web research (Tavily) | Semantic doc search | Comprehensive insights |
| **Risk Assessment** | Culture clashes | Financial red flags | Total risk profile |
| **Document Support** | None | PDF 10-Q/10-K, CIMs | Document-backed analysis |

---

## 🏗️ Architectural Integration

### Phase 1: Database Schema Extensions (Week 1)

**New Models to Add:**

```python
# backend/src/db/models/__init__.py

class Dataroom(SQLModel, table=True):
    """Container for uploaded financial documents"""
    __tablename__ = 'dataroom'
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str
    report_id: Optional[uuid.UUID] = Field(foreign_key="report.id")
    created_at: datetime
    
class FinancialDocument(SQLModel, table=True):
    """Individual financial documents (10-Q, 10-K, CIM)"""
    __tablename__ = 'financial_document'
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    filename: str
    document_type: str  # "10-Q", "10-K", "CIM", "Contract"
    dataroom_id: uuid.UUID = Field(foreign_key="dataroom.id")
    markdown_content: Optional[str]  # Converted by Marker
    extracted_data: Optional[str]  # JSON from LandingAI ADE (39 fields)
    created_at: datetime

class FinancialMetrics(SQLModel, table=True):
    """Computed financial ratios and metrics"""
    __tablename__ = 'financial_metrics'
    id: int = Field(default=None, primary_key=True)
    document_id: uuid.UUID = Field(foreign_key="financial_document.id")
    
    # Extracted Fields (39 from ADE)
    revenue: Optional[float]
    ebitda: Optional[float]
    total_debt: Optional[float]
    shareholders_equity: Optional[float]
    operating_cash_flow: Optional[float]
    # ... (34 more fields)
    
    # Computed Ratios (5 from Pathway)
    debt_to_equity_ratio: Optional[float]
    net_margin: Optional[float]
    roe: Optional[float]
    debt_coverage_ratio: Optional[float]
    current_ratio: Optional[float]
    
    computed_at: datetime

class DocumentChunk(SQLModel, table=True):
    """Text chunks for RAG/semantic search"""
    __tablename__ = 'document_chunk'
    id: int = Field(default=None, primary_key=True)
    document_id: uuid.UUID = Field(foreign_key="financial_document.id")
    chunk_index: int
    content: str  # 1000 chars
    embedding: Optional[str]  # JSON array of 384-dim vector
    
class FinancialRiskFlag(SQLModel, table=True):
    """Identified financial risks"""
    __tablename__ = 'financial_risk_flag'
    id: int = Field(default=None, primary_key=True)
    document_id: uuid.UUID = Field(foreign_key="financial_document.id")
    risk_type: str  # "High Leverage", "Low Liquidity", "Customer Concentration"
    severity: str  # "LOW", "MEDIUM", "HIGH"
    description: str
    cited_source: str  # "10-Q.pdf, Chunk 5"
```

### Phase 2: New Service Integrations (Week 2)

**Services to Add:**

```
backend/src/services/
├── landing_ai.py       # LandingAI ADE API client (39-field extraction)
├── marker_client.py    # PDF → Markdown conversion
├── pathway_client.py   # Financial ratio computation
├── embeddings.py       # sentence-transformers for semantic search
└── financial_rag.py    # Multi-query RAG for document Q&A
```

**Required Dependencies:**

```txt
# Add to backend/requirements.txt
marker-pdf>=0.2.0
sentence-transformers>=2.2.0
pathway>=0.10.0
# LandingAI SDK (check their docs for package name)
```

### Phase 3: New API Endpoints (Week 2)

**Financial Document Management:**

```python
# backend/src/api/v1/datarooms.py

POST   /api/v1/datarooms                    # Create new dataroom
GET    /api/v1/datarooms                    # List all datarooms
GET    /api/v1/datarooms/{id}               # Get dataroom details
DELETE /api/v1/datarooms/{id}               # Delete dataroom

POST   /api/v1/datarooms/{id}/upload        # Upload PDF (10-Q, 10-K, CIM)
GET    /api/v1/datarooms/{id}/documents     # List documents in dataroom
GET    /api/v1/datarooms/{id}/metrics       # Get aggregated financial metrics
POST   /api/v1/datarooms/{id}/analyze       # Trigger financial analysis
POST   /api/v1/datarooms/{id}/search        # Semantic search across documents
```

**Enhanced Reports Integration:**

```python
# backend/src/api/v1/reports.py (EXTEND EXISTING)

# Add financial dataroom to existing report
POST   /api/v1/reports/{id}/attach_dataroom
       Body: {"dataroom_id": "uuid"}

# Get combined analysis (cultural + financial)
GET    /api/v1/reports/{id}/complete_analysis

# Download comprehensive PDF (cultural + financial)
GET    /api/v1/reports/{id}/download-complete-pdf
```

### Phase 4: Frontend Integration (Week 3)

**New Components:**

```typescript
// web/src/components/financial/
├── DataroomUpload.tsx       // Upload 10-Q, 10-K, CIM files
├── FinancialMetricsCard.tsx // Display 39 fields + 5 ratios
├── DocumentViewer.tsx        // View uploaded PDFs with highlights
├── SemanticSearch.tsx        // Search across documents
└── RiskFlagsPanel.tsx        // Display financial red flags
```

**Enhanced Report View:**

```typescript
// web/src/components/report/ReportView.tsx (EXTEND)

// Add new tabs:
// 1. Cultural Analysis (existing)
// 2. Financial Analysis (NEW)
// 3. Combined Summary (NEW)
```

---

## 🔄 Integration Workflow

### User Journey: Complete Due Diligence Report

```mermaid
graph TD
    A[Create Report] --> B[Enter Brands]
    B --> C{Choose Analysis Type}
    
    C -->|Cultural| D[Generate Cultural Analysis]
    C -->|Financial| E[Upload Financial Docs]
    C -->|Both| F[Do Both]
    
    D --> G[Cultural Compatibility Score]
    E --> H[Upload 10-Q/10-K/CIM]
    H --> I[Extract 39 Fields + 5 Ratios]
    I --> J[Identify Financial Risks]
    
    G --> K[Combined Report]
    J --> K
    
    K --> L[AI Chat: Ask Questions]
    L --> M[Download Complete PDF]
```

### Backend Processing Flow

```
1. User uploads PDF to dataroom
   ↓
2. Marker converts PDF → Markdown
   ↓
3. LandingAI ADE extracts 39 financial fields
   ↓
4. Pathway computes 5 financial ratios
   ↓
5. Text chunked (1000 chars, 200 overlap)
   ↓
6. sentence-transformers generates embeddings
   ↓
7. Chunks indexed for semantic search
   ↓
8. Rule-based risk flags generated
   ↓
9. Data saved to PostgreSQL
```

---

## 📊 Combined Report Structure

### Section 1: Executive Summary
- Cultural compatibility score (68.4%)
- Financial health score (NEW: 82.1%)
- Overall deal recommendation

### Section 2: Cultural Analysis (Existing)
- Brand archetypes
- Culture clashes
- Untapped growth opportunities
- Qloo insights

### Section 3: Financial Analysis (NEW)
- Key metrics (39 fields)
- Financial ratios (5 computed)
- Risk flags
- Document citations

### Section 4: Strategic Recommendations
- Integration risks (cultural + financial)
- Synergy opportunities
- Deal structure suggestions

### Section 5: Interactive AI Analyst
- Ask questions about culture OR finances
- Multi-query RAG for document search
- Cited answers from both sources

---

## 🎯 Implementation Phases

### Phase 1: Foundation (Week 1) ✅ In Progress
- [x] Set up PostgreSQL database
- [x] Install backend dependencies
- [x] Start backend server
- [ ] Add new database models
- [ ] Create migration scripts

### Phase 2: Financial Services (Week 2)
- [ ] Integrate LandingAI ADE SDK
- [ ] Implement Marker PDF conversion
- [ ] Add Pathway financial computation
- [ ] Set up sentence-transformers embeddings
- [ ] Build RAG indexing system

### Phase 3: API Development (Week 2)
- [ ] Create dataroom endpoints
- [ ] Implement document upload pipeline
- [ ] Add financial analysis endpoints
- [ ] Extend report endpoints
- [ ] Build semantic search API

### Phase 4: Frontend Integration (Week 3)
- [ ] Design new UI components
- [ ] Implement document upload interface
- [ ] Build financial metrics display
- [ ] Add document viewer with highlights
- [ ] Integrate semantic search UI

### Phase 5: Testing & Polish (Week 4)
- [ ] End-to-end testing
- [ ] Performance optimization
- [ ] API documentation update
- [ ] User guide creation
- [ ] Demo preparation

---

## 🔑 Required API Keys

**Currently Have:**
- ✅ Qloo API Key
- ✅ Google Gemini API Key
- ✅ Tavily API Key

**Need to Add:**
- ⏳ LandingAI API Key (for ADE document extraction)

---

## 💡 Quick Win: Start Small

**Minimal Viable Integration (MVP):**

1. **Add one endpoint**: `POST /api/v1/reports/{id}/upload_financials`
2. **Basic processing**: Just store PDF, no extraction yet
3. **Simple display**: Show uploaded files in report view
4. **Test**: Upload a 10-Q and see it appear

**Then iterate:**
- Add LandingAI extraction
- Add metrics calculation
- Add semantic search
- Add combined PDF export

---

## 📚 Resources & Documentation

**Diligent Repository Structure:**
```
backend/
  ├── main.py              # FastAPI entry point
  ├── routes/
  │   ├── documents.py     # Document upload pipeline
  │   └── chat.py          # RAG-based Q&A
  └── services/
      ├── landing_ai.py    # ADE integration
      ├── pathway_client.py # Financial computation
      └── finance_logic.py  # Risk flag rules
```

**Migration Path:**
1. Copy services from Diligent → DealWitIt/backend/src/services/
2. Adapt database models to use PostgreSQL (not SQLite)
3. Integrate routes into existing v1 API structure
4. Update frontend to call new endpoints

---

## 🚀 Next Steps

### Immediate Actions (Today):
1. Review this integration plan
2. Get LandingAI API key
3. Decide on MVP scope
4. Create feature branch: `feature/financial-integration`

### This Week:
1. Add database models
2. Install new dependencies
3. Implement basic upload endpoint
4. Test with sample 10-Q document

### Success Metrics:
- ✅ Can upload financial documents
- ✅ Can extract 39 fields automatically
- ✅ Can display metrics alongside cultural analysis
- ✅ Can download combined PDF report
- ✅ Can search across both cultural and financial data

---

## 🎉 End Result

**"DealWitIt Pro" - The Complete M&A Due Diligence Platform**

> Analyze both the **cultural fit** (brand compatibility, audience overlap) and **financial viability** (ratios, risks, metrics) of any acquisition target in one unified platform.

**Competitive Advantage:**
- No other platform combines cultural + financial DD
- AI-powered insights from multiple data sources
- Document-backed analysis with full citations
- Interactive Q&A across all data

---

**Ready to start integration? Let me know which phase you'd like to begin with!**

