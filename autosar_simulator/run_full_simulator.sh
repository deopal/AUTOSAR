#!/bin/bash
################################################################################
# AUTOSAR ECU SIMULATOR - Full Featured Version
################################################################################

echo "=========================================================="
echo "  AUTOSAR ECU SIMULATOR - Full Featured Version"
echo "=========================================================="
echo ""
echo "Features:"
echo "  ✓ 30+ Sensors (Engine, Oil, Coolant, Battery, etc.)"
echo "  ✓ 6+ Actuators (Fuel Injection, Ignition, Cooling Fan)"
echo "  ✓ Engine Start/Stop Control"
echo "  ✓ Gear Selection (P/R/N/D/S)"
echo "  ✓ Real-time CAN Message Viewer"
echo "  ✓ Full UDS Diagnostic Services"
echo "  ✓ DTC Management (Read/Clear/Inject)"
echo "  ✓ NvM Block Viewer & Editor"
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

echo "Starting Full-Featured AUTOSAR ECU Simulator..."
echo ""
echo "Web Interface will be available at:"
echo "  → http://localhost:8888"
echo ""
echo "What you can do:"
echo "  • Start/Stop the engine"
echo "  • Control throttle position"
echo "  • Change gears (P/R/N/D/S)"
echo "  • Monitor 30+ live sensors"
echo "  • View real-time CAN messages"
echo "  • Run UDS diagnostic commands"
echo "  • Read/Clear DTCs"
echo "  • View/Edit NvM blocks"
echo ""
echo "Press Ctrl+C to stop"
echo ""

# Run full simulator
python3 autosar_ecu_simulator_full.py
