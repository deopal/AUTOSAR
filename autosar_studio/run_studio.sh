#!/bin/bash
################################################################################
# AUTOSAR Configuration Studio - Launch Script
################################################################################

echo "=========================================================="
echo "  AUTOSAR Configuration Studio"
echo "  Web-Based Arctic Studio Alternative"
echo "=========================================================="
echo ""
echo "Features:"
echo "  ✓ ARXML Configuration Editor"
echo "  ✓ BSW Module Configuration (EcuM, OS, COM, etc.)"
echo "  ✓ RTE Code Generator"
echo "  ✓ Communication Matrix (CAN/LIN)"
echo "  ✓ OS Task Configuration"
echo "  ✓ Port/Signal Mapping"
echo "  ✓ Build System Integration"
echo "  ✓ Debug Output Viewer"
echo ""

# Check Python 3
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3."
    exit 1
fi

echo "✓ Python 3 found: $(python3 --version)"
echo ""

# Navigate to studio directory
cd "$(dirname "$0")"

echo "Starting AUTOSAR Configuration Studio..."
echo ""
echo "Web Interface will be available at:"
echo "  → http://localhost:9000"
echo ""
echo "This is similar to Arctic Studio but web-based!"
echo ""
echo "Press Ctrl+C to stop"
echo ""

# Run studio
python3 autosar_config_studio.py
