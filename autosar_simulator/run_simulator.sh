#!/bin/bash
################################################################################
# AUTOSAR ECU Simulator - Quick Launch Script
################################################################################

echo "=============================================="
echo "  AUTOSAR ECU Simulator"
echo "=============================================="
echo ""

# Check Python 3
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3."
    exit 1
fi

echo "✓ Python 3 found: $(python3 --version)"
echo ""

# Navigate to simulator directory
cd "$(dirname "$0")"

echo "Starting AUTOSAR ECU Simulator..."
echo ""
echo "Web Interface will be available at:"
echo "  → http://localhost:8888"
echo ""
echo "Press Ctrl+C to stop"
echo ""

# Run simulator
python3 autosar_ecu_simulator.py
