# Troubleshooting Guide 🔧

Common issues and solutions for local development.

## Table of Contents

- [Python & Environment Issues](#python--environment-issues)
- [Azure Connection Issues](#azure-connection-issues)
- [Database Issues](#database-issues)
- [API Server Issues](#api-server-issues)
- [Dependency Issues](#dependency-issues)
- [Testing Issues](#testing-issues)

---

## Python & Environment Issues

### ❌ "python3: command not found"

**Problem:** Python is not installed or not in PATH.

**Solution:**
```bash
# macOS
brew install python@3.11

# Ubuntu/Debian
sudo apt update
sudo apt install python3.11 python3.11-venv

# Windows
# Download from https://www.python.org/downloads/
```

Verify:
```bash
python3 --version
which python3
```

### ❌ "Python version 3.x is not supported"

**Problem:** Python version is too old (need 3.11+).

**Solution:**
```bash
# Check version
python3 --version

# Install Python 3.11+
# macOS
brew install python@3.11
brew link python@3.11

# Ubuntu
sudo add-apt-repository ppa:deadsnakes/ppa
sudo apt install python3.11

# Update project to use new version
rm -rf .venv
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### ❌ Virtual environment not activating

**Problem:** `.venv/bin/activate` doesn't work or doesn't change prompt.

**Solution:**

**macOS/Linux:**
```bash
# Ensure you have correct path
ls -la .venv/bin/activate

# Try different activation method
source .venv/bin/activate

# Or use full path
source /full/path/to/agentic-document-extraction/.venv/bin/activate

# Verify activation
which python
# Should show: /path/to/.venv/bin/python
```

**Windows:**
```cmd
# PowerShell
.venv\Scripts\Activate.ps1

# CMD
.venv\Scripts\activate.bat

# If execution policy error on PowerShell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### ❌ "Permission denied" on setup script

**Problem:** Setup script is not executable.

**Solution:**
```bash
chmod +x infra/scripts/setup-local.sh
./infra/scripts/setup-local.sh

# If still fails, run with bash directly
bash infra/scripts/setup-local.sh
```

---

## Azure Connection Issues

### ❌ "CosmosResourceNotFoundError"

**Problem:** Cosmos DB database or container doesn't exist.

**Solution:**
```bash
# Initialize database schema
python -c "
import asyncio
from src.data.cosmos.client import get_cosmos_client

async def init():
    client = get_cosmos_client()
    await client.initialize_schema()
    print('Database initialized')

asyncio.run(init())
"
```

### ❌ "Authentication failed" for Cosmos DB

**Problem:** Invalid credentials in `.env`.

**Solution:**
```bash
# Verify .env has correct values
cat .env | grep COSMOS

# Get correct credentials from Azure
az cosmosdb keys list \
  --name your-cosmos-account \
  --resource-group your-rg \
  --type keys

# Update .env
nano .env
# Set COSMOS_ENDPOINT and COSMOS_KEY
```

### ❌ "Network unreachable" for Azure services

**Problem:** Firewall blocking access or VPN required.

**Solution:**

**Option 1: Add your IP to firewall**
```bash
# Get your IP
curl ifconfig.me

# Add to Cosmos DB firewall (Azure Portal)
# Cosmos DB → Networking → Firewall → Add your IP
```

**Option 2: Enable public access (dev only)**
```bash
# Azure Portal → Cosmos DB → Networking
# Select "All networks" (not recommended for production)
```

**Option 3: Use VPN/Private Network**
- Connect to your organization's VPN
- Ensure route to Azure resources

### ❌ "Rate limit exceeded" errors

**Problem:** Too many requests to Azure services.

**Solution:**
```bash
# Check rate limits in Azure Portal
# Increase throughput or use exponential backoff

# Update settings in .env
MAX_RETRY_ATTEMPTS=5
PROCESSING_TIMEOUT_SECONDS=600
```

### ❌ "Blob not found" errors

**Problem:** Container doesn't exist or blob path incorrect.

**Solution:**
```bash
# Check container exists
az storage container list \
  --account-name your-storage-account

# Create containers if needed
az storage container create \
  --name documents \
  --account-name your-storage-account

az storage container create \
  --name processed \
  --account-name your-storage-account
```

### ❌ "OpenAI deployment not found"

**Problem:** Deployment name in `.env` doesn't match Azure.

**Solution:**
```bash
# List available deployments
az cognitiveservices account deployment list \
  --name your-openai-resource \
  --resource-group your-rg

# Update .env with correct deployment name
AZURE_OPENAI_DEPLOYMENT=gpt-4o  # or your actual deployment name
```

---

## Database Issues

### ❌ "Database 'fsi-documents' not found"

**Problem:** Database not initialized.

**Solution:**
```bash
# Run initialization
python -c "
import asyncio
from src.data.cosmos.client import get_cosmos_client

async def init():
    client = get_cosmos_client()
    await client.create_database_if_not_exists()
    await client.initialize_schema()

asyncio.run(init())
"
```

### ❌ "Container 'documents' not found"

**Problem:** Containers not created.

**Solution:**
```bash
# Create all required containers
python -c "
import asyncio
from src.data.cosmos.client import get_cosmos_client

async def init():
    client = get_cosmos_client()
    await client.create_container_if_not_exists('documents', '/tenantId')
    await client.create_container_if_not_exists('extraction_results', '/tenantId')
    await client.create_container_if_not_exists('tenants', '/id')
    await client.create_container_if_not_exists('audit_logs', '/tenantId')
    print('All containers created')

asyncio.run(init())
"
```

### ❌ "Invalid partition key"

**Problem:** Document has wrong partition key field.

**Solution:**
```python
# Ensure documents have correct partition key
from src.data.cosmos.models.document_record import DocumentRecord

doc = DocumentRecord(
    id="doc-123",
    tenantId="your-tenant",  # This is the partition key!
    document_name="test.pdf",
    # ... other fields
)
```

---

## API Server Issues

### ❌ "Port 8000 already in use"

**Problem:** Another process using port 8000.

**Solution:**

**Option 1: Find and kill process**
```bash
# macOS/Linux
lsof -i :8000
kill -9 <PID>

# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

**Option 2: Use different port**
```bash
uvicorn src.api.main:app --reload --port 8080
```

### ❌ "ModuleNotFoundError: No module named 'src'"

**Problem:** Python can't find src package.

**Solution:**
```bash
# Ensure you're in project root
pwd
# Should show: .../agentic-document-extraction

# Ensure virtual environment is activated
source .venv/bin/activate

# Set PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Or run from correct directory
cd /path/to/agentic-document-extraction
uvicorn src.api.main:app --reload
```

### ❌ "Application startup failed"

**Problem:** Error during startup (usually config issue).

**Solution:**
```bash
# Check logs for specific error
uvicorn src.api.main:app --reload --log-level debug

# Common causes:
# 1. Missing .env file
ls -la .env

# 2. Invalid .env values
cat .env | grep -v '^#'

# 3. Can't connect to Azure
curl -v https://your-cosmos-account.documents.azure.com

# Fix specific issue and restart
```

### ❌ Server crashes with "Event loop closed"

**Problem:** Async operations not properly handled.

**Solution:**
```bash
# Ensure using correct Python version
python --version

# Reinstall dependencies
pip install --force-reinstall -r requirements.txt

# Check for conflicting async libraries
pip list | grep async
```

---

## Dependency Issues

### ❌ "ERROR: Could not find a version that satisfies the requirement"

**Problem:** Package not available for your Python version/platform.

**Solution:**
```bash
# Update pip
pip install --upgrade pip

# Try installing specific package
pip install azure-cosmos==4.5.1

# If fails, check compatible versions
pip index versions azure-cosmos

# Update requirements.txt with compatible version
```

### ❌ "Conflicting dependencies"

**Problem:** Package version conflicts.

**Solution:**
```bash
# Clear pip cache
pip cache purge

# Recreate virtual environment
deactivate
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate

# Install fresh
pip install --upgrade pip
pip install -r requirements.txt
```

### ❌ "azure-identity installation fails"

**Problem:** System dependencies missing.

**Solution:**

**macOS:**
```bash
# Install required tools
brew install libffi openssl

# Reinstall
pip install azure-identity
```

**Ubuntu:**
```bash
# Install build dependencies
sudo apt install build-essential libssl-dev libffi-dev python3-dev

# Reinstall
pip install azure-identity
```

**Windows:**
```bash
# Install Visual C++ Build Tools
# Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/

# Or use pre-built wheels
pip install --only-binary :all: azure-identity
```

---

## Testing Issues

### ❌ "No tests found"

**Problem:** Pytest can't discover tests.

**Solution:**
```bash
# Check test files exist
ls tests/

# Run with verbose discovery
pytest tests/ -v --collect-only

# Ensure you're in project root
pwd

# Run specific test file
pytest tests/conftest.py -v
```

### ❌ "Import errors in tests"

**Problem:** Test can't import src modules.

**Solution:**
```bash
# Add to pytest.ini or pyproject.toml
# [tool.pytest.ini_options]
# pythonpath = "."

# Or set PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Run tests
pytest tests/
```

### ❌ "Fixture not found"

**Problem:** Test fixture not properly defined.

**Solution:**
```bash
# Check conftest.py exists
cat tests/conftest.py

# Check fixture decorator
# Should have @pytest.fixture

# Run with fixture info
pytest tests/ --fixtures
```

### ❌ "Tests hang or timeout"

**Problem:** Async tests not completing.

**Solution:**
```bash
# Ensure pytest-asyncio installed
pip install pytest-asyncio

# Check test has correct decorator
# @pytest.mark.asyncio
# async def test_something():

# Run with timeout
pytest tests/ --timeout=30
```

---

## General Debugging Tips

### Enable Debug Logging

```python
# In .env
LOG_LEVEL=DEBUG

# Or programmatically
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Check Environment Variables

```bash
# Print all environment variables
python -c "from src.config.settings import get_settings; settings = get_settings(); print(settings.model_dump())"
```

### Verify Azure Connectivity

```bash
# Test Cosmos DB
python -c "
from src.data.cosmos.client import get_cosmos_client
client = get_cosmos_client()
print('Cosmos DB connected:', client._get_client())
"

# Test Blob Storage
python -c "
from src.data.storage.blob_client import get_blob_storage_client
client = get_blob_storage_client()
print('Blob Storage connected:', client._get_service_client())
"
```

### Interactive Debugging

```python
# Add to code for debugging
import pdb; pdb.set_trace()

# Or use ipdb (better)
pip install ipdb
import ipdb; ipdb.set_trace()
```

### Check Service Health

```bash
# Azure services status
curl https://status.azure.com/en-us/status

# Your services health
az resource list --resource-group your-rg --query "[].{name:name, state:properties.provisioningState}"
```

---

## Still Having Issues?

### Collect Debug Information

```bash
# Python info
python --version
pip list

# Environment info
uname -a  # Linux/macOS
systeminfo  # Windows

# Package info
pip show azure-cosmos azure-storage-blob fastapi

# Network info
ping 8.8.8.8
nslookup your-cosmos-account.documents.azure.com
```

### Reset Everything

Last resort - complete reset:

```bash
# 1. Backup your .env
cp .env .env.backup

# 2. Clean everything
rm -rf .venv
rm -rf __pycache__
find . -type d -name "*.pyc" -delete
find . -type d -name "__pycache__" -delete

# 3. Recreate
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# 4. Restore config
cp .env.backup .env

# 5. Test
uvicorn src.api.main:app --reload
```

---

## Getting More Help

- Review [LOCAL_DEVELOPMENT.md](LOCAL_DEVELOPMENT.md)
- Check [CLAUDE.md](CLAUDE.md) for architecture
- See [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) for details
- Review Azure service documentation
- Check application logs: Look at terminal output where server runs

**Remember:** Most issues are due to:
1. ❌ Wrong directory (not in project root)
2. ❌ Virtual environment not activated
3. ❌ Missing or incorrect `.env` values
4. ❌ Azure services not created/configured
5. ❌ Firewall blocking Azure access
