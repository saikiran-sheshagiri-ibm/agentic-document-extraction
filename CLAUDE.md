# CLAUDE.md - FSI Document Extraction Platform

## Project Overview

This is an **Agentic Document Extraction Platform** for Financial Services Industry (FSI). The platform ingests diverse financial documents (PDFs, images, scanned forms) and uses AI-powered computer vision and language models to extract structured data with full traceability.

### Business Domain
- **Industry**: Financial Services (Banking, Lending, Insurance)
- **Core Use Cases**: KYC/Onboarding, Mortgage & Loan Processing, Invoice Processing, Credit Underwriting, Tax Document Analysis
- **Key Value**: Automate document-intensive workflows, reduce manual processing by 50-60%, ensure compliance and audit readiness

## Technology Stack

### Core Technologies
- **Language**: Python 3.11+
- **Orchestration**: Azure Durable Tasks Scheduler SDK
- **Multi-Agent Framework**: Azure Agentic Framework
- **AI Orchestration**: Semantic Kernel (as needed)
- **Database**: Azure Cosmos DB (NoSQL API)
- **Storage**: Azure Storage Accounts (Blob & Queue)

### Azure AI Services
- **Azure Document Intelligence** (formerly Form Recognizer): OCR, layout analysis, prebuilt models (invoice, receipt, ID, tax forms)
- **Azure OpenAI Service**: GPT-4o for classification, extraction, and validation tasks

### Infrastructure
- **Compute**: Azure Container Apps / Azure Functions
- **Messaging**: Azure Service Bus / Storage Queues
- **Monitoring**: Azure Monitor, Application Insights, OpenTelemetry
- **IaC**: Bicep templates

## Architecture Layers

```
┌─────────────────────────────────────────────────────────────────┐
│                     API Layer (FastAPI)                         │
├─────────────────────────────────────────────────────────────────┤
│                   Ingestion Layer                               │
│         (Blob Triggers, HTTP Triggers, Queue Triggers)          │
├─────────────────────────────────────────────────────────────────┤
│              Orchestration Layer (Durable Tasks)                │
│    (Workflows: KYC, Loan Processing, Invoice, Tax Analysis)     │
├─────────────────────────────────────────────────────────────────┤
│                Multi-Agent Layer (Azure Agentic)                │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐            │
│  │ Classifier   │ │ Extractor    │ │ Validator    │            │
│  │ Agent        │ │ Agents       │ │ Agents       │            │
│  └──────────────┘ └──────────────┘ └──────────────┘            │
├─────────────────────────────────────────────────────────────────┤
│                 AI Services Layer                               │
│  ┌─────────────────────┐  ┌─────────────────────┐              │
│  │ Azure Document      │  │ Azure OpenAI        │              │
│  │ Intelligence        │  │ Service (GPT-4o)    │              │
│  └─────────────────────┘  └─────────────────────┘              │
├─────────────────────────────────────────────────────────────────┤
│                    Data Layer                                   │
│  ┌─────────────────────┐  ┌─────────────────────┐              │
│  │ Cosmos DB           │  │ Azure Blob Storage  │              │
│  │ (Results/Metadata)  │  │ (Raw Documents)     │              │
│  └─────────────────────┘  └─────────────────────┘              │
├─────────────────────────────────────────────────────────────────┤
│              Observability Layer (OpenTelemetry)                │
└─────────────────────────────────────────────────────────────────┘
```

## Project Structure

```
fsi-document-extraction/
├── src/
│   ├── ingestion/          # Document upload & triggers
│   ├── orchestration/      # Durable Tasks workflows & activities
│   ├── agents/             # Multi-agent system (classification, extraction, validation)
│   ├── document_intelligence/  # Azure Doc Intelligence integration
│   ├── openai_services/    # Azure OpenAI integration
│   ├── semantic_kernel/    # SK plugins (optional)
│   ├── config/             # Tenant config, rules, schemas
│   ├── data/               # Cosmos DB & Storage repositories
│   ├── grounding/          # Bounding box & source traceability
│   ├── observability/      # Telemetry, metrics, tracing
│   └── api/                # REST API endpoints
├── infra/                  # Bicep IaC templates
├── tests/                  # Unit, integration, e2e tests
├── docs/                   # Architecture & API documentation
└── samples/                # Sample documents & notebooks
```

## Key Design Principles

### 1. Grounding & Traceability
Every extracted value MUST include:
- `page_number`: Source page in document
- `bounding_box`: Coordinates `[x1, y1, x2, y2]` 
- `confidence`: Extraction confidence score (0.0-1.0)
- `source_text`: Original text snippet

### 2. Multi-Tenant Configuration
- Tenant-specific extraction schemas stored in Cosmos DB
- Configurable validation rules per tenant/product
- Isolated processing queues per tenant

### 3. Model Selection Strategy
```python
# Routing logic for AI service selection
if document_type in ["invoice", "receipt", "id_card", "tax_form"]:
    use_document_intelligence()  # Prebuilt models
elif document_type == "complex" or confidence < 0.8:
    use_azure_openai()  # GPT-4o fallback
else:
    use_hybrid()  # Both services, merge results
```

### 4. Workflow Patterns
- **Fan-out/Fan-in**: Process multi-page documents in parallel
- **Human-in-the-Loop**: Route low-confidence extractions for review
- **Retry with Backoff**: Handle transient failures gracefully

## Coding Standards

### Python Style
- Follow PEP 8 and use `ruff` for linting
- Type hints required for all function signatures
- Use Pydantic models for data validation
- Async/await for I/O operations

### Naming Conventions
```python
# Classes: PascalCase
class DocumentClassifierAgent:
    pass

# Functions/Methods: snake_case
async def extract_fields(document: Document) -> ExtractionResult:
    pass

# Constants: UPPER_SNAKE_CASE
MAX_BATCH_SIZE = 10000
DEFAULT_CONFIDENCE_THRESHOLD = 0.85

# Private methods: leading underscore
def _validate_bounding_box(bbox: list[float]) -> bool:
    pass
```

### File Organization
- One class per file for agents and models
- Group related utilities in single modules
- Keep files under 300 lines; split if larger

### Error Handling
```python
# Use custom exceptions
class DocumentProcessingError(Exception):
    def __init__(self, document_id: str, stage: str, message: str):
        self.document_id = document_id
        self.stage = stage
        super().__init__(f"[{stage}] {document_id}: {message}")

# Always log with context
logger.error(
    "Extraction failed",
    extra={
        "document_id": doc.id,
        "tenant_id": tenant.id,
        "error_type": type(e).__name__
    }
)
```

## Common Commands

```bash
# Setup virtual environment
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Run linting
ruff check src/
ruff format src/

# Run tests
pytest tests/unit -v
pytest tests/integration -v --cov=src

# Run locally
uvicorn src.api.main:app --reload --port 8000

# Deploy infrastructure
az deployment sub create --location eastus --template-file infra/bicep/main.bicep --parameters infra/bicep/parameters/dev.bicepparam
```

## Environment Variables

```bash
# Azure Authentication
AZURE_TENANT_ID=
AZURE_CLIENT_ID=
AZURE_CLIENT_SECRET=

# Cosmos DB
COSMOS_ENDPOINT=https://<account>.documents.azure.com:443/
COSMOS_DATABASE=fsi-documents
COSMOS_KEY=  # Or use managed identity

# Storage
STORAGE_ACCOUNT_NAME=
STORAGE_CONNECTION_STRING=

# Document Intelligence
DOCUMENT_INTELLIGENCE_ENDPOINT=https://<region>.api.cognitive.microsoft.com/
DOCUMENT_INTELLIGENCE_KEY=

# Azure OpenAI
AZURE_OPENAI_ENDPOINT=https://<resource>.openai.azure.com/
AZURE_OPENAI_KEY=
AZURE_OPENAI_DEPLOYMENT=gpt-4o

# Application
LOG_LEVEL=INFO
ENVIRONMENT=development
DEFAULT_TENANT_ID=default
```

## Key Interfaces

### Document Input Model
```python
class DocumentInput(BaseModel):
    document_id: str
    tenant_id: str
    file_path: str  # Blob storage path
    document_type: str | None = None  # Optional hint
    metadata: dict[str, Any] = {}
    priority: int = 5  # 1=highest, 10=lowest
```

### Extraction Result Model
```python
class ExtractionResult(BaseModel):
    document_id: str
    tenant_id: str
    document_type: str
    status: Literal["success", "partial", "failed", "review_required"]
    fields: list[ExtractedField]
    confidence_score: float
    processing_time_ms: int
    grounding_metadata: GroundingMetadata
    validation_results: list[ValidationResult]
    created_at: datetime
```

### Extracted Field Model
```python
class ExtractedField(BaseModel):
    field_name: str
    value: Any
    data_type: str
    confidence: float
    page_number: int
    bounding_box: list[float]  # [x1, y1, x2, y2]
    source_text: str | None = None
```

## Agent Responsibilities

| Agent | Purpose | Input | Output |
|-------|---------|-------|--------|
| `DocumentClassifierAgent` | Classify document type | Raw document | Document type + confidence |
| `RoutingAgent` | Route to appropriate extraction pipeline | Classified document | Workflow selection |
| `FieldExtractorAgent` | Extract key-value fields | Document + schema | Extracted fields with grounding |
| `TableExtractorAgent` | Extract tabular data | Document pages | Structured table data |
| `SchemaValidatorAgent` | Validate against expected schema | Extracted fields | Validation results |
| `CrossDocValidatorAgent` | Cross-validate multiple documents | Multiple extractions | Consistency report |
| `DataNormalizerAgent` | Normalize formats (dates, currency) | Raw extracted values | Normalized values |

## Testing Strategy

### Unit Tests
- Mock Azure services using `pytest-mock`
- Test each agent in isolation
- Test validation rules independently

### Integration Tests
- Use Azurite for local Storage emulation
- Use Cosmos DB emulator for database tests
- Test workflow orchestration end-to-end

### E2E Tests
- Process sample documents through full pipeline
- Validate output schema compliance
- Measure extraction accuracy against ground truth

## Performance Targets

| Metric | Target |
|--------|--------|
| Single document processing | < 5 seconds |
| Batch throughput | 10,000 docs/hour |
| Extraction accuracy | > 95% |
| System availability | 99.9% |
| API response time (p95) | < 200ms |

## Security Considerations

- Use Managed Identities for Azure service authentication
- Encrypt all data at rest and in transit
- Implement tenant isolation at data layer
- Log all access for audit compliance
- PII handling: mask sensitive fields in logs
- Follow OWASP guidelines for API security

## References

- [Azure Document Intelligence Documentation](https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/)
- [Azure OpenAI Service](https://learn.microsoft.com/en-us/azure/ai-services/openai/)
- [Azure Durable Tasks](https://learn.microsoft.com/en-us/azure/azure-functions/durable/)
- [Semantic Kernel Python](https://github.com/microsoft/semantic-kernel)
- [Azure Agentic Framework](https://learn.microsoft.com/en-us/azure/ai-services/)

## Contact

For questions about this project architecture, refer to the project documents in `/docs/` or reach out to the platform team.
