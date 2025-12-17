#!/bin/bash

# Video Downloader Backend Setup Script for Linux/Mac

echo ""
echo "========================================"
echo "   Universal Video Downloader Setup"
echo "========================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 is not installed"
    echo "Please install Python 3.8+ from https://www.python.org"
    exit 1
fi

echo "[OK] Python is installed"
python3 --version

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "========================================"
echo "   Setup Complete!"
echo "========================================"
echo ""
echo "Next steps:"
echo ""
echo "1. Activate virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "2. Run the Flask server:"
echo "   python app.py"
echo ""
echo "3. Server will start on http://localhost:5000"
echo ""
echo "Make sure to update API_BASE in frontend/pages/home.tsx"
echo "to point to your backend URL"
echo ""
