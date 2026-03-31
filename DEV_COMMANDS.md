# Developer Command Reference 📋

Quick reference for common development commands.

## 🔄 Daily Workflow Commands

### Start Your Day

```bash
# 1. Navigate to project
cd agentic-document-extraction

# 2. Pull latest changes
git pull origin main

# 3. Activate environment
source .venv/bin/activate  # macOS/Linux
# .venv\Scripts\activate   # Windows

# 4. Update dependencies (if needed)
pip install -r requirements.txt

# 5. Start server
uvicorn src.api.main:app --reload
```

### During Development

```bash
# Run tests continuously
pytest tests/ -v --looponfail

# Format code before commit
ruff format src/ tests/

# Check code quality
ruff check src/

# Type check
mypy src/
```

### End Your Day

```bash
# Run full test suite
pytest tests/ --cov=src

# Commit changes
git add .
git commit -m "Description of changes"
git push origin your-branch
```

---

## 🚀 Server Commands

### Start Server

```bash
# Development mode (auto-reload)
uvicorn src.api.main:app --reload

# Custom port
uvicorn src.api.main:app --reload --port 8080

# Accessible from network
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

# With debug logging
uvicorn src.api.main:app --reload --log-level debug
```

### Stop Server

```bash
# Ctrl+C in terminal where server is running

# Or find and kill process
lsof -i :8000  # macOS/Linux
kill -9 <PID>

netstat -ano | findstr :8000  # Windows
taskkill /PID <PID> /F
```

---

## 🧪 Testing Commands

### Run Tests

```bash
# All tests
pytest tests/

# Verbose output
pytest tests/ -v

# Specific file
pytest tests/unit/test_config.py

# Specific test
pytest tests/unit/test_config.py::test_settings_validation

# With markers
pytest tests/ -m "not slow"

# Stop on first failure
pytest tests/ -x

# Last failed tests only
pytest tests/ --lf
```

### Coverage

```bash
# Generate coverage report
pytest tests/ --cov=src

# HTML report
pytest tests/ --cov=src --cov-report=html

# View HTML report
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
start htmlcov/index.html  # Windows

# Missing lines only
pytest tests/ --cov=src --cov-report=term-missing
```

---

## 🔍 Code Quality Commands

### Formatting

```bash
# Format with ruff (recommended)
ruff format src/
ruff format tests/

# Format specific file
ruff format src/api/main.py

# Check what would be formatted (dry run)
ruff format --check src/

# Format with black (alternative)
black src/
```

### Linting

```bash
# Check all issues
ruff check src/

# Auto-fix issues
ruff check src/ --fix

# Specific rules
ruff check src/ --select E,F,I

# Ignore specific rules
ruff check src/ --ignore E501

# Check specific file
ruff check src/api/main.py
```

### Type Checking

```bash
# Check all files
mypy src/

# Specific file
mypy src/api/main.py

# Ignore missing imports
mypy src/ --ignore-missing-imports

# Strict mode
mypy src/ --strict
```

---

## 🗄️ Database Commands

### Initialize Schema

```bash
# Create database and containers
python -c "
import asyncio
from src.data.cosmos.client import get_cosmos_client

async def init():
    client = get_cosmos_client()
    await client.initialize_schema()
    print('✅ Schema initialized')

asyncio.run(init())
"
```

### Query Documents

```bash
# List documents for tenant
python -c "
import asyncio
from src.data.cosmos.repositories.document_repository import DocumentRepository

async def list_docs():
    repo = DocumentRepository()
    docs = await repo.list_by_tenant('default', limit=10)
    for doc in docs:
        print(f'{doc.id}: {doc.document_name} [{doc.status}]')

asyncio.run(list_docs())
"
```

### Query Extractions

```bash
# List extraction results
python -c "
import asyncio
from src.data.cosmos.repositories.extraction_result_repository import ExtractionResultRepository

async def list_results():
    repo = ExtractionResultRepository()
    results = await repo.list_by_tenant('default', limit=10)
    for result in results:
        print(f'{result.id}: {result.document_type} - {result.status}')

asyncio.run(list_results())
"
```

---

## 🌐 API Testing Commands

### Health Checks

```bash
# Basic health
curl http://localhost:8000/health

# Readiness probe
curl http://localhost:8000/health/readiness

# Liveness probe
curl http://localhost:8000/health/liveness

# Pretty print JSON
curl http://localhost:8000/health | jq
```

### Document Operations

```bash
# Upload document
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -F "file=@test.pdf" \
  -F "tenant_id=default"

# Get document
curl "http://localhost:8000/api/v1/documents/doc-123?tenant_id=default"

# Delete document
curl -X DELETE "http://localhost:8000/api/v1/documents/doc-123?tenant_id=default"

# List documents (using httpie - prettier)
http GET "http://localhost:8000/api/v1/documents?tenant_id=default"
```

### Extraction Operations

```bash
# Get extraction result
curl "http://localhost:8000/api/v1/extractions/extraction-123?tenant_id=default"

# Get by document ID
curl "http://localhost:8000/api/v1/extractions/document/doc-123?tenant_id=default"

# List extractions
curl "http://localhost:8000/api/v1/extractions?tenant_id=default&limit=10"

# Filter by status
curl "http://localhost:8000/api/v1/extractions?tenant_id=default&status=success"

# Require review
curl "http://localhost:8000/api/v1/extractions?tenant_id=default&requires_review=true"
```

---

## 📦 Dependency Commands

### Install/Update

```bash
# Install all dependencies
pip install -r requirements.txt

# Install specific package
pip install azure-cosmos

# Install with specific version
pip install azure-cosmos==4.5.1

# Update specific package
pip install --upgrade azure-cosmos

# Update all packages (careful!)
pip install --upgrade -r requirements.txt
```

### List/Info

```bash
# List installed packages
pip list

# Show package info
pip show azure-cosmos

# List outdated packages
pip list --outdated

# Check for conflicts
pip check
```

### Save Dependencies

```bash
# Generate requirements.txt
pip freeze > requirements.txt

# Or just update specific package
pip freeze | grep azure-cosmos >> requirements.txt
```

---

## 🔧 Environment Commands

### Virtual Environment

```bash
# Create new environment
python3 -m venv .venv

# Activate
source .venv/bin/activate  # macOS/Linux
.venv\Scripts\activate     # Windows

# Deactivate
deactivate

# Delete and recreate
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Environment Variables

```bash
# Check current environment
python -c "from src.config.settings import get_settings; print(get_settings().environment)"

# View all settings
python -c "from src.config.settings import get_settings; import json; print(json.dumps(get_settings().model_dump(), indent=2, default=str))"

# Test specific setting
python -c "from src.config.settings import get_settings; print(get_settings().cosmos_endpoint)"
```

---

## 🐛 Debugging Commands

### Interactive Shell

```bash
# Python shell with project context
python

>>> from src.config.settings import get_settings
>>> settings = get_settings()
>>> print(settings.cosmos_endpoint)
```

```bash
# IPython (better)
pip install ipython
ipython

In [1]: from src.api.main import app
In [2]: print(app.routes)
```

### Logs

```bash
# View server logs (while running)
# Just watch terminal where uvicorn is running

# Save logs to file
uvicorn src.api.main:app --reload 2>&1 | tee app.log

# Watch logs live
tail -f app.log
```

### Test Connectivity

```bash
# Test Cosmos DB
python -c "
from src.data.cosmos.client import get_cosmos_client
client = get_cosmos_client()
print('✅ Cosmos DB connected')
"

# Test Blob Storage
python -c "
from src.data.storage.blob_client import get_blob_storage_client
client = get_blob_storage_client()
print('✅ Blob Storage connected')
"

# Test Document Intelligence
python -c "
from src.document_intelligence.client import get_document_intelligence_client
client = get_document_intelligence_client()
print('✅ Document Intelligence connected')
"

# Test OpenAI
python -c "
from src.openai_services.client import get_azure_openai_client
client = get_azure_openai_client()
print('✅ Azure OpenAI connected')
"
```

---

## 🚢 Azure Commands

### Login & Setup

```bash
# Login to Azure
az login

# Show current account
az account show

# Set subscription
az account set --subscription "Your Subscription"

# List subscriptions
az account list --output table
```

### Resource Management

```bash
# List resources
az resource list --resource-group rg-fsi-docextract-dev

# Get Cosmos DB keys
az cosmosdb keys list \
  --name your-cosmos-account \
  --resource-group your-rg

# Get Storage connection string
az storage account show-connection-string \
  --name yourstorageaccount \
  --resource-group your-rg

# Get Document Intelligence key
az cognitiveservices account keys list \
  --name your-doc-intelligence \
  --resource-group your-rg

# Get OpenAI key
az cognitiveservices account keys list \
  --name your-openai \
  --resource-group your-rg
```

### Deploy Infrastructure

```bash
# Deploy Bicep template
az deployment group create \
  --resource-group rg-fsi-docextract-dev \
  --template-file infra/bicep/main.bicep \
  --parameters environment=dev

# Check deployment status
az deployment group list \
  --resource-group rg-fsi-docextract-dev \
  --output table
```

---

## 📊 Utility Commands

### Code Statistics

```bash
# Count lines of code
find src -name "*.py" | xargs wc -l

# Count files
find src -name "*.py" | wc -l

# File sizes
du -sh src/
du -sh tests/
```

### Search Code

```bash
# Find text in files
grep -r "DocumentClassifier" src/

# Find files by name
find src -name "*agent*.py"

# Find recent changes
find src -mtime -7  # Modified in last 7 days
```

### Clean Up

```bash
# Remove Python cache
find . -type d -name "__pycache__" -exec rm -rf {} +
find . -type f -name "*.pyc" -delete
find . -type f -name "*.pyo" -delete

# Remove test artifacts
rm -rf .pytest_cache
rm -rf htmlcov
rm -f .coverage

# Clean everything
rm -rf __pycache__ .pytest_cache htmlcov .coverage
find . -type d -name "__pycache__" -delete
```

---

## 🎯 Quick Commands Cheat Sheet

```bash
# Most common commands
source .venv/bin/activate               # Activate environment
uvicorn src.api.main:app --reload      # Start server
pytest tests/ -v                        # Run tests
ruff format src/                        # Format code
curl http://localhost:8000/health       # Test API
python -m IPython                       # Interactive shell
```

## 📝 Command Aliases (Optional)

Add to your `~/.bashrc` or `~/.zshrc`:

```bash
# Agentic Doc Extraction aliases
alias ade-activate='source .venv/bin/activate'
alias ade-server='uvicorn src.api.main:app --reload'
alias ade-test='pytest tests/ -v'
alias ade-format='ruff format src/ tests/'
alias ade-check='ruff check src/'
alias ade-health='curl http://localhost:8000/health | jq'
```

Then:
```bash
source ~/.bashrc  # Reload
ade-activate      # Use alias
```

---

**Pro Tip:** Bookmark this file and keep it open while developing!
