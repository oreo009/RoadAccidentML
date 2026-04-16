#!/bin/bash
# Unix/Linux/macOS Script to fix and start the accident-risk backend

echo ""
echo "========================================"
echo "  Accident Risk API - Setup Helper"
echo "========================================"
echo ""

# Change to backend directory
if [ ! -d "backend" ]; then
    echo "Error: backend directory not found"
    echo "Please run this from the accident-risk-ai root directory"
    exit 1
fi

cd backend

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "Error creating venv. Ensure Python 3.9+ is installed"
        exit 1
    fi
fi

# Activate venv
echo "Activating virtual environment..."
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "Error activating venv"
    exit 1
fi

# Upgrade pip
echo ""
echo "Upgrading pip..."
python -m pip install --upgrade pip
if [ $? -ne 0 ]; then
    echo "Warning: pip upgrade had issues, continuing anyway..."
fi

# Clear pip cache
echo ""
echo "Clearing pip cache..."
python -m pip cache purge

# Install/reinstall requirements
echo ""
echo "Installing dependencies (this may take 2-5 minutes)..."
echo "Using pre-built wheels for faster installation..."
python -m pip install -r requirements.txt --prefer-binary --no-cache-dir
if [ $? -ne 0 ]; then
    echo ""
    echo "!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!"
    echo "ERROR: Dependency installation failed"
    echo "!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!"
    echo ""
    echo "Possible solutions:"
    echo "1. Try running fix_installation.py:"
    echo "   python fix_installation.py"
    echo ""
    echo "2. Use Python 3.11 or 3.12 instead of 3.14:"
    echo "   python3.11 -m venv venv"
    echo "   source venv/bin/activate"
    echo "   pip install -r requirements.txt"
    echo ""
    echo "3. Check TROUBLESHOOTING.md for more solutions"
    echo ""
    exit 1
fi

# Verify installation
echo ""
echo "Verifying installation..."
python verify_setup.py
if [ $? -ne 0 ]; then
    echo "Warning: Some verification checks failed"
fi

# Start the server
echo ""
echo "========================================"
echo "  Starting Backend Server"
echo "========================================"
echo ""
echo "Server will run at: http://localhost:5000"
echo "API Documentation: http://localhost:5000/api/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 5000
