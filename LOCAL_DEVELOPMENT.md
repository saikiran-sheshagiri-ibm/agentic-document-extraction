# Local Development Guide

Quick start guide for setting up and running the Agentic Document Extraction Platform on your local machine.

## Prerequisites

Before you begin, ensure you have:

- ✅ **Python 3.11+** installed ([Download](https://www.python.org/downloads/))
- ✅ **Git** installed
- ✅ **Azure Subscription** with access to required services
- ✅ **Code Editor** (VS Code, PyCharm, etc.)
- ✅ **Terminal/Command Line** access

### Check Your Python Version

```bash
python3 --version
# Should show: Python 3.11.x or higher
```

## Step 1: Clone and Navigate

```bash
cd /path/to/your/workspace
cd agentic-document-extraction
```

## Step 2: Automated Setup (Recommended)

### Run the Setup Script

```bash
# Make script executable (if not already)
chmod +x infra/scripts/setup-local.sh

# Run setup
./infra/scripts/setup-local.sh
```

This script will:
- ✅ Create Python virtual environment
- ✅ Install all dependencies
- ✅ Create .env file from template
- ✅ Set up directory structure

**Skip to Step 5 if automated setup succeeds!**

## Step 3: Manual Setup (Alternative)

If the automated script doesn't work, follow these manual steps:

### 3.1 Create Virtual Environment

```bash
python3 -m venv .venv
```

### 3.2 Activate Virtual Environment

**macOS/Linux:**
```bash
source .venv/bin/activate
```

**Windows:**
```cmd
.venv\Scripts\activate
```

You should see `(.venv)` in your terminal prompt.

### 3.3 Upgrade pip

```bash
pip install --upgrade pip
```

### 3.4 Install Dependencies

```bash
# Core dependencies
pip install -r requirements.txt

# Development dependencies (optional but recommended)
pip install pytest pytest-asyncio pytest-cov pytest-mock ruff mypy black ipython jupyter
```

## Step 4: Configure Azure Services

### 4.1 Create .env File

```bash
# Copy the example
cp .env.example .env
```

### 4.2 Get Azure Credentials

You need to set up Azure services and get their credentials. Here's how:

#### Option A: Use Existing Azure Resources

If you already have Azure resources deployed:

```bash
# Open .env file
nano .env  # or code .env (VS Code) or vim .env
```

Update these **required** variables:

```bash
# Azure Authentication
AZURE_TENANT_ID=your-tenant-id
AZURE_CLIENT_ID=your-client-id
AZURE_CLIENT_SECRET=your-client-secret

# Cosmos DB
COSMOS_ENDPOINT=https://your-cosmos-account.documents.azure.com:443/
COSMOS_KEY=your-cosmos-primary-key

# Storage
STORAGE_ACCOUNT_NAME=yourstorageaccount
STORAGE_CONNECTION_STRING=DefaultEndpointsProtocol=https;AccountName=...

# Document Intelligence
DOCUMENT_INTELLIGENCE_ENDPOINT=https://your-region.api.cognitive.microsoft.com/
DOCUMENT_INTELLIGENCE_KEY=your-doc-intelligence-key

# Azure OpenAI
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_KEY=your-openai-key
AZURE_OPENAI_DEPLOYMENT=gpt-4o
```

#### Option B: Deploy New Azure Resources

If you need to create new resources:

```bash
# Login to Azure
az login

# Set your subscription
az account set --subscription "Your Subscription Name"

# Create resource group
az group create \
  --name rg-fsi-docextract-dev \
  --location eastus

# Deploy infrastructure using Bicep
az deployment group create \
  --resource-group rg-fsi-docextract-dev \
  --template-file infra/bicep/main.bicep \
  --parameters environment=dev

# Get the output values and update .env
```

#### Get Connection Strings from Azure Portal

1. **Cosmos DB**:
   - Go to Azure Portal → Cosmos DB Account → Keys
   - Copy URI and Primary Key

2. **Storage Account**:
   - Go to Azure Portal → Storage Account → Access Keys
   - Copy Connection String

3. **Document Intelligence**:
   - Go to Azure Portal → Document Intelligence → Keys and Endpoint
   - Copy Endpoint and Key

4. **Azure OpenAI**:
   - Go to Azure Portal → Azure OpenAI → Keys and Endpoint
   - Copy Endpoint and Key
   - Note your deployment name (e.g., "gpt-4o")

### 4.3 Verify Configuration

```bash
# Check if .env file is properly configured
cat .env | grep -v '^#' | grep -v '^$'
```

## Step 5: Initialize Database

Initialize the Cosmos DB schema:

```bash
# Ensure virtual environment is activated
source .venv/bin/activate  # or .venv\Scripts\activate on Windows

# Run initialization script
python -c "
import asyncio
from src.data.cosmos.client import get_cosmos_client

async def init():
    print('Initializing Cosmos DB schema...')
    client = get_cosmos_client()
    await client.initialize_schema()
    print('✅ Database schema initialized successfully!')
    print('   - Database: fsi-documents')
    print('   - Containers: documents, extraction_results, tenants, audit_logs')

asyncio.run(init())
"
```

Expected output:
```
Initializing Cosmos DB schema...
✅ Database schema initialized successfully!
   - Database: fsi-documents
   - Containers: documents, extraction_results, tenants, audit_logs
```

## Step 6: Run the Application

### 6.1 Start the API Server

```bash
# Make sure virtual environment is activated
source .venv/bin/activate  # or .venv\Scripts\activate on Windows

# Start the server
uvicorn src.api.main:app --reload --port 8000
```

Expected output:
```
INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### 6.2 Verify the Server is Running

**Option 1: Browser**
- Open: http://localhost:8000
- You should see: `{"name": "Agentic Document Extraction API", "version": "0.1.0", "status": "running"}`

**Option 2: Curl**
```bash
curl http://localhost:8000/
```

### 6.3 Access API Documentation

Open in your browser:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Step 7: Test the API

### 7.1 Health Check

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:00:00Z",
  "components": {
    "cosmos_db": {"status": "healthy", ...},
    "blob_storage": {"status": "healthy", ...},
    ...
  }
}
```

### 7.2 Upload a Test Document

Create a test PDF or use an existing one:

```bash
# Upload document
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@samples/documents/test.pdf" \
  -F "tenant_id=default"
```

Expected response:
```json
{
  "document_id": "doc-xxxxx",
  "message": "Document uploaded successfully",
  "status": "uploaded"
}
```

### 7.3 Retrieve Document Metadata

```bash
# Replace {document_id} with the ID from previous step
curl "http://localhost:8000/api/v1/documents/{document_id}?tenant_id=default"
```

## Step 8: Run Tests

### 8.1 Run All Tests

```bash
# Activate virtual environment
source .venv/bin/activate

# Run tests
pytest tests/ -v
```

### 8.2 Run Tests with Coverage

```bash
pytest tests/ --cov=src --cov-report=html --cov-report=term
```

View coverage report:
```bash
# Open coverage report in browser
open htmlcov/index.html  # macOS
# or
xdg-open htmlcov/index.html  # Linux
# or
start htmlcov/index.html  # Windows
```

### 8.3 Run Specific Tests

```bash
# Test a specific file
pytest tests/unit/test_config.py -v

# Test a specific function
pytest tests/unit/test_agents/test_classifier.py::test_classification -v
```

## Common Development Tasks

### Code Formatting

```bash
# Format code with ruff
ruff format src/ tests/

# Or use black
black src/ tests/
```

### Linting

```bash
# Check code quality
ruff check src/

# Auto-fix issues
ruff check src/ --fix
```

### Type Checking

```bash
# Check types with mypy
mypy src/
```

### Interactive Python Shell

```bash
# Start IPython with project context
python -m IPython

# Then import and use modules
from src.config.settings import get_settings
settings = get_settings()
print(settings.environment)
```

### Database Queries

```bash
# Interactive database exploration
python -c "
import asyncio
from src.data.cosmos.repositories.document_repository import DocumentRepository

async def explore():
    repo = DocumentRepository()
    docs = await repo.list_by_tenant('default', limit=10)
    for doc in docs:
        print(f'{doc.id}: {doc.document_name} - {doc.status}')

asyncio.run(explore())
"
```

## Development Workflow

### Typical Daily Workflow

1. **Start your day:**
   ```bash
   cd agentic-document-extraction
   source .venv/bin/activate
   git pull origin main
   pip install -r requirements.txt  # If dependencies changed
   ```

2. **Make changes:**
   - Edit code in `src/`
   - Write tests in `tests/`

3. **Test your changes:**
   ```bash
   # Run affected tests
   pytest tests/unit/test_your_module.py -v

   # Format and lint
   ruff format src/
   ruff check src/
   ```

4. **Run the application:**
   ```bash
   uvicorn src.api.main:app --reload
   ```

5. **Test manually:**
   - Use Swagger UI at http://localhost:8000/docs
   - Or use curl/Postman

6. **Commit changes:**
   ```bash
   git add .
   git commit -m "Your descriptive commit message"
   git push origin your-branch
   ```

## Troubleshooting

### Problem: "Python version not found"

**Solution:**
```bash
# Check Python installation
which python3
python3 --version

# Install Python 3.11+ if needed
# macOS: brew install python@3.11
# Ubuntu: sudo apt install python3.11
# Windows: Download from python.org
```

### Problem: "Module not found" errors

**Solution:**
```bash
# Ensure virtual environment is activated
source .venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt

# Verify installation
pip list | grep azure
```

### Problem: "Connection to Cosmos DB failed"

**Solution:**
```bash
# Check .env configuration
cat .env | grep COSMOS

# Test connectivity
az cosmosdb show --name your-cosmos-account --resource-group your-rg

# Verify credentials are correct
# Check if firewall allows your IP
```

### Problem: "Port 8000 already in use"

**Solution:**
```bash
# Find process using port 8000
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows

# Kill the process or use different port
uvicorn src.api.main:app --reload --port 8080
```

### Problem: "Import errors in tests"

**Solution:**
```bash
# Run from project root
cd /path/to/agentic-document-extraction

# Set PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Run tests
pytest tests/
```

### Problem: "Azure authentication fails"

**Solution:**
```bash
# Login to Azure CLI
az login

# Check current subscription
az account show

# Set correct subscription
az account set --subscription "Your Subscription Name"

# Verify service principal permissions
az role assignment list --assignee your-client-id
```

## Environment-Specific Tips

### VS Code Setup

Create `.vscode/settings.json`:
```json
{
  "python.defaultInterpreterPath": ".venv/bin/python",
  "python.linting.enabled": true,
  "python.linting.ruffEnabled": true,
  "python.formatting.provider": "black",
  "python.testing.pytestEnabled": true,
  "python.testing.pytestArgs": ["tests"]
}
```

### PyCharm Setup

1. File → Settings → Project → Python Interpreter
2. Add Interpreter → Existing Environment
3. Select `.venv/bin/python`

### Docker Alternative (Optional)

If you prefer Docker:

```bash
# Build image
docker build -t fsi-docextract .

# Run container
docker run -p 8000:8000 --env-file .env fsi-docextract
```

## Quick Reference

### Essential Commands

```bash
# Activate environment
source .venv/bin/activate

# Start server
uvicorn src.api.main:app --reload

# Run tests
pytest tests/ -v

# Format code
ruff format src/

# Check health
curl http://localhost:8000/health
```

### Key URLs

- API Root: http://localhost:8000
- Swagger Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health Check: http://localhost:8000/health

### Important Files

- Environment: `.env`
- Dependencies: `requirements.txt`
- Configuration: `src/config/settings.py`
- Main API: `src/api/main.py`

## Next Steps

Once you have local development running:

1. 📖 Read the [Architecture Documentation](docs/architecture/overview.md)
2. 🤖 Review [Agent Design](docs/agents/agent-design.md)
3. 🔧 Explore [API Examples](docs/api/openapi.yaml)
4. 🚀 Check [Deployment Guide](docs/deployment/azure-setup.md)

## Getting Help

- Review `CLAUDE.md` for design principles
- Check `IMPLEMENTATION_SUMMARY.md` for what's implemented
- See `SETUP.md` for detailed setup information
- Read inline code documentation

---

**Happy Coding! 🎉**

If you encounter issues not covered here, check the logs in the terminal where you started the server, or review the Azure service health in the Azure Portal.
