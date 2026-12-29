#!/bin/bash
set -euo pipefail

# Setup script for Wikipedia project
VENV_DIR="wikienv"
PYTHON="python3"

if ! command -v $PYTHON &> /dev/null; then
    echo "Error: $PYTHON not found. Please install Python 3.7+."
    exit 1
fi

echo "Creating virtual environment..."
$PYTHON -m venv "$VENV_DIR"
echo "Virtual environment created at $VENV_DIR"

echo "Installing dependencies..."
"$VENV_DIR/bin/pip" install -q --upgrade pip setuptools wheel
"$VENV_DIR/bin/pip" install -q -r requirements-dev.txt
echo "Dependencies installed"

echo ""
echo "Development environment ready!"
echo "Run: source $VENV_DIR/bin/activate"
