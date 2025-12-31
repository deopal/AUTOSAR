#!/bin/bash
################################################################################
# AUTOSAR Environment Status Checker
################################################################################

echo "=========================================="
echo "  AUTOSAR Environment Status Check"
echo "=========================================="
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Configuration Studio
echo -n "Configuration Studio (Port 9000): "
if curl -s -o /dev/null -w "%{http_code}" http://localhost:9000 | grep -q "200"; then
    echo -e "${GREEN}✅ RUNNING${NC}"
    echo "   URL: http://localhost:9000"
else
    echo -e "${RED}❌ NOT RUNNING${NC}"
    echo "   Start: cd autosar_studio && ./run_studio.sh"
fi
echo ""

# Check ECU Simulator
echo -n "ECU Simulator (Port 8888): "
if curl -s -o /dev/null -w "%{http_code}" http://localhost:8888 | grep -q "200"; then
    echo -e "${GREEN}✅ RUNNING${NC}"
    echo "   URL: http://localhost:8888"
else
    echo -e "${RED}❌ NOT RUNNING${NC}"
    echo "   Start: cd autosar_simulator && ./run_full_simulator.sh"
fi
echo ""

# Check Runtime Demo
echo -n "Runtime Demo Executable: "
if [ -x "/Users/deopalindra/Documents/LLD/AUTOSAR/autosar_runtime_demo" ]; then
    echo -e "${GREEN}✅ READY${NC}"
    echo "   Run: cd /Users/deopalindra/Documents/LLD/AUTOSAR && ./autosar_runtime_demo"
else
    echo -e "${RED}❌ NOT FOUND${NC}"
    echo "   Compile: gcc -o autosar_runtime_demo autosar_runtime_demo.c -lpthread"
fi
echo ""

# Check Classic Platform
echo -n "Classic Platform: "
if [ -d "/Users/deopalindra/Documents/LLD/AUTOSAR/classic-platform" ]; then
    echo -e "${GREEN}✅ AVAILABLE${NC}"
    echo "   Location: /Users/deopalindra/Documents/LLD/AUTOSAR/classic-platform/"
    BOARD_COUNT=$(ls -1 /Users/deopalindra/Documents/LLD/AUTOSAR/classic-platform/boards/ 2>/dev/null | wc -l | tr -d ' ')
    echo "   Supported Boards: ${BOARD_COUNT}"
else
    echo -e "${RED}❌ NOT FOUND${NC}"
fi
echo ""

echo "=========================================="
echo "  Quick Links"
echo "=========================================="
echo "Configuration Studio: http://localhost:9000"
echo "ECU Simulator:        http://localhost:8888"
echo ""
echo "Documentation:"
echo "  START_HERE.md"
echo "  SYSTEM_STATUS.md"
echo "  AUTOSAR_STUDIO_GUIDE.md"
echo "  FULL_SIMULATOR_FEATURES.md"
echo "  AUTOSAR_RUNTIME_EXECUTION_GUIDE.md"
echo ""

# API Tests
echo "=========================================="
echo "  API Health Checks"
echo "=========================================="

echo -n "Configuration Studio API: "
if curl -s http://localhost:9000/api/status >/dev/null 2>&1; then
    echo -e "${GREEN}✅ OK${NC}"
    echo "   Test: curl http://localhost:9000/api/status | python3 -m json.tool"
else
    echo -e "${YELLOW}⚠️  Not accessible${NC}"
fi

echo ""
echo -n "ECU Simulator API: "
if curl -s http://localhost:8888/api/sensors >/dev/null 2>&1; then
    echo -e "${GREEN}✅ OK${NC}"
    echo "   Test: curl http://localhost:8888/api/sensors | python3 -m json.tool"
else
    echo -e "${YELLOW}⚠️  Not accessible${NC}"
fi

echo ""
echo "=========================================="
echo ""
