# ⚡ AUTOSAR - Quick Reference Card

## 🟢 Running Services

```
Configuration Studio:  http://localhost:9000  (Arctic Studio alternative)
ECU Simulator:         http://localhost:8888  (Full AUTOSAR ECU)
Documentation:         http://localhost:8080  (If nginx running)
```

---

## 🚀 One-Line Commands

### Start Everything:
```bash
cd /Users/deopalindra/Documents/LLD/AUTOSAR
cd autosar_studio && ./run_studio.sh &
cd autosar_simulator && ./run_full_simulator.sh &
```

### Check Status:
```bash
cd /Users/deopalindra/Documents/LLD/AUTOSAR && ./check_status.sh
```

### Run AUTOSAR OS Demo:
```bash
cd /Users/deopalindra/Documents/LLD/AUTOSAR && ./autosar_runtime_demo
```

---

## 📊 API Quick Tests

### Configuration Studio (Port 9000):
```bash
# Status
curl http://localhost:9000/api/status | python3 -m json.tool

# BSW Modules
curl http://localhost:9000/api/bsw_modules | python3 -m json.tool

# Configure EcuM
curl -X POST http://localhost:9000/api/configure/ecum \
     -H "Content-Type: application/json" \
     -d '{"EcuMMainFunctionPeriod": 10}'

# Generate RTE
curl -X POST http://localhost:9000/api/generate/rte
```

### ECU Simulator (Port 8888):
```bash
# All Signals (26 signals)
curl http://localhost:8888/api/signals | python3 -m json.tool

# Start Engine
curl -X POST http://localhost:8888/api/control/engine \
     -H "Content-Type: application/json" \
     -d '{"action": "start"}'

# Set Throttle to 50%
curl -X POST http://localhost:8888/api/control/throttle \
     -H "Content-Type: application/json" \
     -d '{"value": 50}'

# Shift to Drive
curl -X POST http://localhost:8888/api/control/gear \
     -H "Content-Type: application/json" \
     -d '{"gear": 3}'

# Read DTCs
curl http://localhost:8888/api/dtcs | python3 -m json.tool

# UDS: Read Engine RPM (Service 0x22, DID 0x0001)
curl -X POST http://localhost:8888/api/diagnostic/uds \
     -H "Content-Type: application/json" \
     -d '{"request": [34, 0, 1]}'
```

---

## 📁 Key File Locations

```
Configuration Studio:  /Users/deopalindra/Documents/LLD/AUTOSAR/autosar_studio/
ECU Simulator:         /Users/deopalindra/Documents/LLD/AUTOSAR/autosar_simulator/
Runtime Demo:          /Users/deopalindra/Documents/LLD/AUTOSAR/autosar_runtime_demo
Classic Platform:      /Users/deopalindra/Documents/LLD/AUTOSAR/classic-platform/
Documentation:         /Users/deopalindra/Documents/LLD/AUTOSAR/*.md
```

---

## 🎯 Common Tasks

### Task 1: Configure EcuM Module
```bash
# Open browser: http://localhost:9000
# Click "BSW Configuration" → "EcuM" tab
# Set Main Function Period: 10 ms
# Click "Configure & Generate"
# Check: projects/MyAUTOSARProject/config/EcuM.arxml
```

### Task 2: Test Engine Start
```bash
# Open browser: http://localhost:8888
# Click "Start Engine" button
# Watch ENGINE_STATE change from 0 → 1 → 2
# ENGINE_RPM increases from 0 → 800+
```

### Task 3: Send UDS Diagnostic
```bash
# In simulator webpage:
# UDS Command: 0x22 0x0001
# Click "Send"
# Response: 0x62 0x00 0x01 [RPM_HIGH] [RPM_LOW]
```

### Task 4: Build for Hardware
```bash
cd /Users/deopalindra/Documents/LLD/AUTOSAR/classic-platform
make BOARDDIR=stm32f407 BDIR=examples/autosar_demo all
# Output: build/autosar_demo/autosar_demo.elf
```

---

## 🔍 Quick Diagnostics

### Is Configuration Studio Running?
```bash
curl -s http://localhost:9000/api/status >/dev/null && echo "✅ RUNNING" || echo "❌ NOT RUNNING"
```

### Is ECU Simulator Running?
```bash
curl -s http://localhost:8888/api/signals >/dev/null && echo "✅ RUNNING" || echo "❌ NOT RUNNING"
```

### Check Processes:
```bash
ps aux | grep -E 'autosar_config_studio|autosar_ecu_simulator_full' | grep -v grep
```

### Check Ports:
```bash
lsof -i :9000  # Config Studio
lsof -i :8888  # ECU Simulator
```

### Kill Services:
```bash
lsof -ti:9000 | xargs kill -9  # Stop Config Studio
lsof -ti:8888 | xargs kill -9  # Stop ECU Simulator
```

---

## 📚 Documentation Quick Links

| Document | Purpose |
|----------|---------|
| [START_HERE.md](START_HERE.md) | **Start here first!** |
| [SYSTEM_STATUS.md](SYSTEM_STATUS.md) | Current system status |
| [FINAL_DELIVERY_SUMMARY.md](FINAL_DELIVERY_SUMMARY.md) | Complete delivery summary |
| [AUTOSAR_STUDIO_GUIDE.md](AUTOSAR_STUDIO_GUIDE.md) | Configuration Studio guide |
| [FULL_SIMULATOR_FEATURES.md](FULL_SIMULATOR_FEATURES.md) | ECU Simulator features |
| [AUTOSAR_RUNTIME_EXECUTION_GUIDE.md](AUTOSAR_RUNTIME_EXECUTION_GUIDE.md) | Runtime demo proof |
| [AUTOSAR_DEVELOPMENT_GUIDE.md](AUTOSAR_DEVELOPMENT_GUIDE.md) | Development workflow |
| [BSW_MODULE_REFERENCE.md](BSW_MODULE_REFERENCE.md) | 60+ BSW modules |

---

## 🎨 Simulator Signals Reference

### Engine Signals:
```
ENGINE_TEMP        Range: -40 to 150°C
ENGINE_RPM         Range: 0 to 8000 RPM
ENGINE_LOAD        Range: 0 to 100%
ENGINE_STATE       Values: 0=OFF, 1=CRANKING, 2=RUNNING
```

### Fuel Signals:
```
FUEL_LEVEL         Range: 0 to 100%
FUEL_PRESSURE      Range: 0 to 100 PSI
FUEL_INJECTION     Range: 0 to 100% (actuator)
```

### Vehicle Signals:
```
VEHICLE_SPEED      Range: 0 to 300 km/h
GEAR_POSITION      Values: 0=P, 1=R, 2=N, 3=D, 4=S
THROTTLE_POS       Range: 0 to 100%
```

### Battery & Electrical:
```
BATTERY_VOLTAGE    Range: 9.0 to 16.0 V
IGNITION_TIMING    Range: -10 to 50° (actuator)
```

### Temperature Sensors:
```
COOLANT_TEMP       Range: -40 to 130°C
OIL_TEMP           Range: -40 to 150°C
INTAKE_TEMP        Range: -40 to 100°C
```

### Actuators:
```
COOLING_FAN        Range: 0 to 100%
AC_COMPRESSOR      Values: 0=OFF, 1=ON
```

---

## 🔧 UDS Services Reference

### Diagnostic Session Control (0x10):
```bash
curl -X POST http://localhost:8888/api/diagnostic/uds \
     -H "Content-Type: application/json" \
     -d '{"request": [16, 3]}'  # Switch to Extended Session
# Response: [80, 3]
```

### ECU Reset (0x11):
```bash
curl -X POST http://localhost:8888/api/diagnostic/uds \
     -d '{"request": [17, 1]}'  # Hard Reset
# Response: [81, 1]
```

### Read Data By Identifier (0x22):
```bash
# Read Engine RPM (DID 0x0001)
curl -X POST http://localhost:8888/api/diagnostic/uds \
     -d '{"request": [34, 0, 1]}'
# Response: [98, 0, 1, <RPM_HIGH>, <RPM_LOW>]

# Read Engine Temp (DID 0x0002)
curl -X POST http://localhost:8888/api/diagnostic/uds \
     -d '{"request": [34, 0, 2]}'
```

### Write Data By Identifier (0x2E):
```bash
# Write calibration data
curl -X POST http://localhost:8888/api/diagnostic/uds \
     -d '{"request": [46, 0, 16, 100, 50]}'
# Response: [110, 0, 16]
```

### Read DTC Information (0x19):
```bash
# Report Number of DTCs
curl -X POST http://localhost:8888/api/diagnostic/uds \
     -d '{"request": [25, 1, 255]}'
# Response: [89, 1, <DTC_COUNT>]
```

### Clear DTC (0x14):
```bash
curl -X POST http://localhost:8888/api/diagnostic/uds \
     -d '{"request": [20, 255, 255, 255]}'
# Response: [84]
```

### Security Access (0x27):
```bash
# Request Seed
curl -X POST http://localhost:8888/api/diagnostic/uds \
     -d '{"request": [39, 1]}'
# Response: [103, 1, <SEED>]

# Send Key
curl -X POST http://localhost:8888/api/diagnostic/uds \
     -d '{"request": [39, 2, <KEY>]}'
# Response: [103, 2]
```

---

## 💡 Pro Tips

### Tip 1: Automation with Python
```python
import requests

# Start engine
requests.post('http://localhost:8888/api/control/engine',
              json={'action': 'start'})

# Wait for engine to warm up
import time
time.sleep(2)

# Set throttle to 75%
requests.post('http://localhost:8888/api/control/throttle',
              json={'value': 75})

# Read all signals
signals = requests.get('http://localhost:8888/api/signals').json()
print(f"Engine RPM: {signals['ENGINE_RPM']}")
print(f"Engine Temp: {signals['ENGINE_TEMP']}°C")
```

### Tip 2: Monitor Signals in Real-Time
```bash
# Watch ENGINE_RPM change
watch -n 0.5 'curl -s http://localhost:8888/api/signals | python3 -c "import sys,json; print(\"RPM:\", json.load(sys.stdin)[\"ENGINE_RPM\"])"'
```

### Tip 3: Generate Complete AUTOSAR Project
```python
import requests
base = 'http://localhost:9000'

# Configure all BSW modules
for module in ['EcuM', 'Os', 'Com', 'CanIf']:
    requests.post(f'{base}/api/configure/{module.lower()}',
                  json={f'{module}MainFunctionPeriod': 10})

# Add RTE component
requests.post(f'{base}/api/add_rte_component',
              json={'name': 'MyComponent', 'type': 'APPLICATION'})

# Add CAN messages
for i in range(5):
    requests.post(f'{base}/api/add_can_message',
                  json={'name': f'Msg{i}', 'id': 0x100 + i})

# Generate everything
requests.post(f'{base}/api/generate/rte')
requests.post(f'{base}/api/generate/com')
requests.post(f'{base}/api/generate/os')

print("Project generated!")
```

---

## 🏁 Quick Start (New User)

### 1. First Run (30 seconds):
```bash
cd /Users/deopalindra/Documents/LLD/AUTOSAR
./check_status.sh
# See what's running
```

### 2. Try Simulator (2 minutes):
```bash
# Open: http://localhost:8888
# Click "Start Engine"
# Change gear to "D"
# Set throttle to 50%
# Watch sensors change!
```

### 3. Try Configuration (5 minutes):
```bash
# Open: http://localhost:9000
# Click "BSW Configuration" → "EcuM"
# Set some parameters
# Click "Configure & Generate"
# Check build log!
```

### 4. See Real OS (1 minute):
```bash
cd /Users/deopalindra/Documents/LLD/AUTOSAR
./autosar_runtime_demo
# Watch tasks execute
# Press Ctrl+C after 10 seconds
# See statistics!
```

**You're now an AUTOSAR developer! 🎉**

---

## ⚠️ Troubleshooting

### Problem: Port already in use
```bash
# Kill process on port
lsof -ti:9000 | xargs kill -9
lsof -ti:8888 | xargs kill -9

# Restart
cd autosar_studio && ./run_studio.sh &
cd autosar_simulator && ./run_full_simulator.sh &
```

### Problem: Can't connect to services
```bash
# Check if running
ps aux | grep autosar

# Check ports
lsof -i :9000
lsof -i :8888

# Restart if needed
./check_status.sh
```

### Problem: Runtime demo doesn't execute
```bash
# Recompile
cd /Users/deopalindra/Documents/LLD/AUTOSAR
gcc -o autosar_runtime_demo autosar_runtime_demo.c -lpthread

# Make executable
chmod +x autosar_runtime_demo

# Run
./autosar_runtime_demo
```

---

## 📞 Quick Help

**Need Help?** Check these files:
1. [START_HERE.md](START_HERE.md) - Overview
2. [FINAL_DELIVERY_SUMMARY.md](FINAL_DELIVERY_SUMMARY.md) - Complete guide
3. `./check_status.sh` - System status

**URLs:**
- Configuration: http://localhost:9000
- Simulator: http://localhost:8888

**Commands:**
```bash
./check_status.sh                    # Check everything
cd autosar_studio && ./run_studio.sh # Start config studio
cd autosar_simulator && ./run_full_simulator.sh # Start simulator
./autosar_runtime_demo               # Run OS demo
```

---

**Quick Reference - Keep this handy! 📋✨**
