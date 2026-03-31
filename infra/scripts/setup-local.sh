#!/bin/bash

# Local development setup script for FSI Document Extraction Platform

set -e

echo "========================================="
echo "FSI Document Extraction - Local Setup"
echo "========================================="

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

if ! python3 -c 'import sys; assert sys.version_info >= (3, 11)' 2>/dev/null; then
    echo "Error: Python 3.11 or higher is required"
    exit 1
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
    echo "Virtual environment created"
else
    echo "Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source .venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

# Install development dependencies
echo ""
echo "Installing development dependencies..."
if [ -f "requirements-dev.txt" ]; then
    pip install -r requirements-dev.txt
fi

# Create .env file if it doesn't exist
echo ""
if [ ! -f ".env" ]; then
    echo "Creating .env file from .env.example..."
    cp .env.example .env
    echo ".env file created. Please update with your configuration."
else
    echo ".env file already exists"
fi

# Create sample directories
echo ""
echo "Creating sample directories..."
mkdir -p samples/documents/{invoices,tax_forms,id_documents,bank_statements}
echo "Sample directories created"

echo ""
echo "========================================="
echo "Setup complete!"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Update .env file with your Azure credentials"
echo "2. Activate virtual environment: source .venv/bin/activate"
echo "3. Run the application: uvicorn src.api.main:app --reload"
echo "4. Access API docs at: http://localhost:8000/docs"
echo ""
echo "For tests, run: pytest tests/"
echo ""
