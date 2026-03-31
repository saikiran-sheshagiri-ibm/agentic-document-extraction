# Quick Start Checklist ⚡

Get up and running in 5 minutes!

## ✅ Prerequisites Check

```bash
# Verify Python version (need 3.11+)
python3 --version

# Verify you're in the project directory
pwd
# Should show: .../agentic-document-extraction
```

## 🚀 Fast Setup (5 Steps)

### 1. Run Setup Script
```bash
chmod +x infra/scripts/setup-local.sh
./infra/scripts/setup-local.sh
```

### 2. Configure Azure
```bash
# Copy environment template
cp .env.example .env

# Edit with your Azure credentials
nano .env
# OR
code .env  # If using VS Code
```

**Minimum required in .env:**
- `COSMOS_ENDPOINT`
- `COSMOS_KEY`
- `STORAGE_ACCOUNT_NAME`
- `STORAGE_CONNECTION_STRING`
- `DOCUMENT_INTELLIGENCE_ENDPOINT`
- `DOCUMENT_INTELLIGENCE_KEY`
- `AZURE_OPENAI_ENDPOINT`
- `AZURE_OPENAI_KEY`

### 3. Activate Environment
```bash
source .venv/bin/activate
```

### 4. Initialize Database
```bash
python -c "import asyncio; from src.data.cosmos.client import get_cosmos_client; asyncio.run(get_cosmos_client().initialize_schema())"
```

### 5. Start Server
```bash
uvicorn src.api.main:app --reload
```

## ✨ Verify It Works

### Check API is Running
```bash
curl http://localhost:8000/
```

**Expected:** `{"name": "Agentic Document Extraction API", ...}`

### Check Health
```bash
curl http://localhost:8000/health
```

**Expected:** `{"status": "healthy", ...}`

### View API Docs
Open in browser: **http://localhost:8000/docs**

## 📤 Test Upload

```bash
# Create a test file
echo "Test document" > test.txt

# Upload it
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -F "file=@test.txt" \
  -F "tenant_id=default"
```

**Expected:** `{"document_id": "doc-...", "message": "Document uploaded successfully", ...}`

## 🧪 Run Tests

```bash
pytest tests/ -v
```

## 📚 Next Steps

- Read full guide: [LOCAL_DEVELOPMENT.md](LOCAL_DEVELOPMENT.md)
- Explore API: http://localhost:8000/docs
- Review architecture: [CLAUDE.md](CLAUDE.md)

## ⚠️ Common Issues

**Port already in use:**
```bash
uvicorn src.api.main:app --reload --port 8080
```

**Module not found:**
```bash
source .venv/bin/activate
pip install -r requirements.txt
```

**Azure connection fails:**
- Check `.env` has correct values
- Verify Azure resources exist
- Confirm your IP is not blocked

---

**Need more details?** See [LOCAL_DEVELOPMENT.md](LOCAL_DEVELOPMENT.md) for comprehensive instructions.
