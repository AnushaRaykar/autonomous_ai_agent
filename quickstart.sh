#!/bin/bash
# Quick Start Script for Autonomous AI Agent Demo
# Automates setup and runs the full demo

echo "======================================================================"
echo "Autonomous AI Agent - 60-Minute Build Challenge"
echo "Quick Start & Demo Setup"
echo "======================================================================"
echo ""

# Check Python installation
echo "[1/5] Checking Python installation..."
if ! command -v python &> /dev/null; then
    echo "ERROR: Python not found. Please install Python 3.10+"
    exit 1
fi
PYTHON_VERSION=$(python --version 2>&1 | awk '{print $2}')
echo "✓ Python $PYTHON_VERSION found"
echo ""

# Setup virtual environment
echo "[2/5] Setting up virtual environment..."
if [ ! -d "venv" ]; then
    python -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "[3/5] Activating virtual environment..."
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi
echo "✓ Virtual environment activated"
echo ""

# Install dependencies
echo "[4/5] Installing dependencies..."
pip install -q -r requirements.txt
echo "✓ Dependencies installed"
echo ""

# Check .env file
echo "[5/5] Checking configuration..."
if [ ! -f ".env" ]; then
    echo "⚠ WARNING: .env file not found!"
    echo "  Please create .env file with: GEMINI_API_KEY=your_key_here"
    echo "  Get your free API key from: https://ai.google.dev/"
    echo ""
    read -p "  Enter your Gemini API Key: " API_KEY
    echo "GEMINI_API_KEY=$API_KEY" > .env
    echo "✓ .env file created"
else
    echo "✓ .env file found"
fi
echo ""

# Summary
echo "======================================================================"
echo "Setup Complete!"
echo "======================================================================"
echo ""
echo "To run the server:"
echo "  uvicorn app.main:app --reload"
echo ""
echo "To run tests (in another terminal):"
echo "  python test_agent.py"
echo ""
echo "API Documentation:"
echo "  http://localhost:8000/docs"
echo ""
echo "For more information, see README.md"
echo ""
