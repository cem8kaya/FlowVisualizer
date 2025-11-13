#!/bin/bash
# Setup script for Telecom Callflow Visualizer

set -e

echo "======================================"
echo " Telecom Callflow Visualizer Setup   "
echo "======================================"
echo ""

# Check Python version
echo "[1/6] Checking Python version..."
python3 --version || { echo "Error: Python 3 not found. Please install Python 3.8+"; exit 1; }

# Check TShark installation
echo "[2/6] Checking TShark installation..."
if ! command -v tshark &> /dev/null; then
    echo "TShark not found. Attempting to install..."

    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        sudo apt-get update
        sudo apt-get install -y tshark
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        brew install wireshark
    else
        echo "Please install TShark manually for your operating system."
        exit 1
    fi
else
    echo "TShark found: $(tshark --version | head -n 1)"
fi

# Create virtual environment
echo "[3/6] Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
echo "[4/6] Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create necessary directories
echo "[5/6] Creating necessary directories..."
mkdir -p uploads

# Set permissions
echo "[6/6] Setting up permissions..."
chmod +x run.py

echo ""
echo "======================================"
echo " Setup Complete!                      "
echo "======================================"
echo ""
echo "To start the application:"
echo "  1. Activate virtual environment: source venv/bin/activate"
echo "  2. Run the application: python run.py"
echo "  3. Open browser: http://localhost:5000"
echo ""
echo "For Docker deployment:"
echo "  docker-compose up -d"
echo ""
