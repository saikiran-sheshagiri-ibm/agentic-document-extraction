# Setup Guide

This guide will help you set up the Agentic Document Extraction Platform for local development.

## Prerequisites

- Python 3.11 or higher
- Azure subscription with access to:
  - Azure Cosmos DB
  - Azure Blob Storage
  - Azure Document Intelligence (Form Recognizer)
  - Azure OpenAI Service
- Git

## Quick Start

### 1. Clone and Setup

```bash
# Make setup script executable
chmod +x infra/scripts/setup-local.sh

# Run setup script
./infra/scripts/setup-local.sh
```

### 2. Configure Environment

Update the `.env` file with your Azure credentials:

```bash
# Copy example and edit
cp .env.example .env
nano .env  # or use your preferred editor
```

Required environment variables:
- `AZURE_TENANT_ID`
- `AZURE_CLIENT_ID`
- `AZURE_CLIENT_SECRET`
- `COSMOS_ENDPOINT`
- `COSMOS_KEY`
- `STORAGE_ACCOUNT_NAME`
- `STORAGE_CONNECTION_STRING`
- `DOCUMENT_INTELLIGENCE_ENDPOINT`
- `DOCUMENT_INTELLIGENCE_KEY`
- `AZURE_OPENAI_ENDPOINT`
- `AZURE_OPENAI_KEY`

### 3. Initialize Database

```bash
# Activate virtual environment
source .venv/bin/activate

# Initialize Cosmos DB schema
python -c "
from src.data.cosmos.client import get_cosmos_client
import asyncio

async def init():
    client = get_cosmos_client()
    await client.initialize_schema()
    print('Database schema initialized')

asyncio.run(init())
"
```

### 4. Run the Application

```bash
# Start the API server
uvicorn src.api.main:app --reload --port 8000

# Access API documentation
open http://localhost:8000/docs
```

## Manual Setup

If you prefer to set up manually:

### 1. Create Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Install Development Dependencies

```bash
pip install pytest pytest-asyncio pytest-cov pytest-mock ruff mypy black
```

## Development Workflow

### Running Tests

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test file
pytest tests/unit/test_agents/test_classifier.py
```

### Code Quality

```bash
# Format code
ruff format src/

# Lint code
ruff check src/

# Type checking
mypy src/
```

### Running Locally

```bash
# Run API server
uvicorn src.api.main:app --reload

# Run with custom port
uvicorn src.api.main:app --reload --port 8080

# Run with custom host (allow external access)
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

## Azure Infrastructure Deployment

### Using Bicep

```bash
# Login to Azure
az login

# Set subscription
az account set --subscription "Your Subscription Name"

# Create resource group
az group create --name rg-fsi-docextract-dev --location eastus

# Deploy infrastructure
az deployment group create \
  --resource-group rg-fsi-docextract-dev \
  --template-file infra/bicep/main.bicep \
  --parameters infra/bicep/parameters/dev.bicepparam
```

### Get Connection Strings

```bash
# Get Cosmos DB connection string
az cosmosdb keys list --name <cosmos-account-name> --resource-group <rg-name> --type connection-strings

# Get Storage connection string
az storage account show-connection-string --name <storage-account-name> --resource-group <rg-name>

# Get Document Intelligence endpoint and key
az cognitiveservices account show --name <doc-intelligence-name> --resource-group <rg-name>
az cognitiveservices account keys list --name <doc-intelligence-name> --resource-group <rg-name>

# Get Azure OpenAI endpoint and key
az cognitiveservices account show --name <openai-name> --resource-group <rg-name>
az cognitiveservices account keys list --name <openai-name> --resource-group <rg-name>
```

## Testing the API

### Using curl

```bash
# Health check
curl http://localhost:8000/health

# Upload document
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@samples/documents/test.pdf" \
  -F "tenant_id=default"

# Get document
curl "http://localhost:8000/api/v1/documents/{document_id}?tenant_id=default"
```

### Using the API Documentation

1. Navigate to `http://localhost:8000/docs`
2. Explore available endpoints
3. Try out requests using the interactive UI

## Project Structure

```
agentic-document-extraction/
├── src/
│   ├── api/                    # FastAPI application
│   ├── agents/                 # Multi-agent system
│   ├── config/                 # Configuration & schemas
│   ├── data/                   # Data layer (Cosmos, Storage)
│   ├── document_intelligence/  # Azure Document Intelligence
│   ├── grounding/              # Coordinate tracking
│   ├── ingestion/              # Document ingestion
│   ├── observability/          # Telemetry & monitoring
│   ├── openai_services/        # Azure OpenAI integration
│   └── orchestration/          # Workflow orchestration
├── tests/                      # Test suite
├── infra/                      # Infrastructure as Code
├── docs/                       # Documentation
└── samples/                    # Sample documents
```

## Common Issues

### Import Errors

If you encounter import errors, ensure:
1. Virtual environment is activated
2. All dependencies are installed
3. You're running Python from the project root

### Azure Connection Issues

If you have connection issues:
1. Verify credentials in `.env` file
2. Check Azure service endpoints are correct
3. Ensure your IP is not blocked by firewalls
4. Verify service principal has necessary permissions

### Database Issues

If Cosmos DB operations fail:
1. Ensure database and containers exist
2. Check partition key configuration
3. Verify connection string is correct

## Next Steps

1. Review the [Architecture Documentation](docs/architecture/overview.md)
2. Explore the [API Documentation](docs/api/openapi.yaml)
3. Read the [Agent Design Guide](docs/agents/agent-design.md)
4. Check the [Deployment Guide](docs/deployment/azure-setup.md)

## Support

For issues or questions:
1. Check existing documentation in `/docs`
2. Review the code examples in `/samples`
3. Consult the CLAUDE.md file for design principles
