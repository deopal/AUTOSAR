# 🎨 AUTOSAR Configuration Studio - Complete Guide

## Overview

**AUTOSAR Configuration Studio** is a web-based alternative to Arctic Studio (Eclipse-based AUTOSAR IDE), providing a modern interface for AUTOSAR Classic Platform development workflows.

---

## 🚀 Quick Start

```bash
cd /Users/deopalindra/Documents/LLD/AUTOSAR/autosar_studio
./run_studio.sh
```

**Open browser:** http://localhost:9000

---

## ✨ Features (Arctic Studio Equivalent)

### 1. **ARXML Configuration Editor** ✅
   - Create and edit AUTOSAR XML files
   - Module-specific configurations
   - Parameter forms with validation
   - XML generation from GUI

### 2. **BSW Module Configuration** ✅
   - EcuM (ECU State Manager)
   - Os (Operating System)
   - Com (Communication Stack)
   - CanIf, CanTp (CAN Interface/Transport)
   - Dcm (Diagnostic Communication Manager)
   - Dem (Diagnostic Event Manager)
   - NvM, Fee, Fls (Memory Stack)
   - Module state tracking (Not Configured → Configured → Generated)

### 3. **RTE Code Generator** ✅
   - Add Software Components (SWC)
   - Define RTE Ports (Sender/Receiver)
   - Configure Interfaces
   - Generate Rte.h header file
   - Generate Rte_<Component>.c files

### 4. **Communication Matrix Viewer** ✅
   - CAN message configuration
   - Signal mapping
   - Message ID management
   - Cycle time configuration
   - Sender/Receiver assignment
   - Generate Com_Cfg.c

### 5. **OS Task Configuration** ✅
   - Task creation
   - Priority assignment
   - Stack size configuration
   - Autostart settings
   - Event configuration
   - Generate Os_Cfg.c

### 6. **Build System Integration** ✅
   - Build log viewer
   - Real-time build status
   - Code generation tracking
   - File path display

### 7. **Debug Output Viewer** ✅
   - Real-time debug messages
   - Log level filtering
   - Module-based organization
   - Timestamp tracking

### 8. **Project Management** ✅
   - Project overview dashboard
   - Module statistics
   - Configuration progress tracking
   - Project structure visualization

---

## 📊 Interface Overview

### Main Sections

```
┌─────────────────────────────────────────────────────────┐
│  AUTOSAR Configuration Studio         Project Status    │
├───────────┬─────────────────────────────────────────────┤
│           │                                             │
│  Sidebar  │           Content Area                      │
│           │                                             │
│  • BSW    │  ┌─────────────────────────────────────┐  │
│  • RTE    │  │                                     │  │
│  • COM    │  │   Configuration Panels              │  │
│  • OS     │  │                                     │  │
│  • Build  │  │   Forms, Tables, Visualizations     │  │
│  • Debug  │  │                                     │  │
│           │  └─────────────────────────────────────┘  │
└───────────┴─────────────────────────────────────────────┘
```

### Color Coding (Like Arctic Studio)

- **Gray Dot (●)**: Not Configured
- **Cyan Dot (●)**: Configured
- **Blue Dot (●)**: Code Generated

---

## 🔧 Workflow Examples

### Example 1: Configure EcuM Module

1. **Open Studio**
   ```bash
   ./run_studio.sh
   ```

2. **Navigate to BSW Configuration**
   - Click "BSW Configuration" in sidebar
   - Select "EcuM" tab

3. **Configure Parameters**
   - Main Function Period: 10 ms
   - Run Minimum Duration: 5000 ms
   - NvM Read Timeout: 10000 ms

4. **Generate ARXML**
   - Click "Configure & Generate"
   - ARXML file created at: `projects/MyAUTOSARProject/config/EcuM.arxml`

5. **Verify in Build Log**
   - Click "Build Log" in sidebar
   - See: "Generated ARXML for EcuM: ..."

### Example 2: Generate RTE Code

1. **Add Software Component**
   - Navigate to "RTE Generator"
   - Component Name: "EngineControl"
   - Component Type: "APPLICATION"
   - Click "Add Component"

2. **Add RTE Port** (via API)
   ```javascript
   fetch('/api/add_rte_port', {
       method: 'POST',
       headers: {'Content-Type': 'application/json'},
       body: JSON.stringify({
           name: 'ThrottlePosition',
           type: 'RECEIVER',
           interface: 'SR_Uint8',
           component: 'EngineControl'
       })
   });
   ```

3. **Generate RTE**
   - Click "Generate RTE Code"
   - Header file created: `projects/MyAUTOSARProject/generated/Rte.h`

4. **View Generated Code**
   ```c
   // Rte.h
   typedef struct {
     // Component: EngineControl
     uint8 ThrottlePosition_data;
   } Rte_EngineControl_Type;

   Std_ReturnType Rte_Read_EngineControl_ThrottlePosition(uint8* data);
   ```

### Example 3: Create Communication Matrix

1. **Add CAN Message**
   - Navigate to "Communication Matrix"
   - Message Name: "EngineStatus"
   - Message ID: 0x100
   - Cycle Time: 100 ms
   - Click "Add Message"

2. **Add CAN Signal** (via API)
   ```javascript
   fetch('/api/add_can_signal', {
       method: 'POST',
       headers: {'Content-Type': 'application/json'},
       body: JSON.stringify({
           name: 'EngineRPM',
           message_id: 0x100,
           start_bit: 0,
           length: 16,
           byte_order: 'LITTLE_ENDIAN',
           value_type: 'UNSIGNED',
           factor: 0.25,
           offset: 0,
           unit: 'rpm'
       })
   });
   ```

3. **Generate COM Config**
   - Click "Generate COM Config"
   - File created: `projects/MyAUTOSARProject/generated/Com_Cfg.c`

4. **View Generated Config**
   ```c
   // Com_Cfg.c
   const ComMessageConfig_t ComMessageConfig[] = {
     {
       .messageId = 0x100,
       .messageName = "EngineStatus",
       .dlc = 8,
       .cycleTime = 100,
     },
   };

   const ComSignalConfig_t ComSignalConfig[] = {
     {
       .signalName = "EngineRPM",
       .messageId = 0x100,
       .startBit = 0,
       .length = 16,
       .factor = 0.25,
       .offset = 0.0,
     },
   };
   ```

### Example 4: Configure OS Tasks

1. **Add Task**
   - Navigate to "OS Tasks"
   - Task Name: "Task_10ms"
   - Priority: 10
   - Stack Size: 512
   - Click "Add Task"

2. **Add More Tasks**
   - "Task_100ms" (Priority: 5, Stack: 512)
   - "Task_Background" (Priority: 1, Stack: 1024)

3. **Generate OS Config**
   - Click "Generate OS Config"
   - File created: `projects/MyAUTOSARProject/generated/Os_Cfg.c`

4. **View Generated Config**
   ```c
   // Os_Cfg.c
   TASK(Task_10ms) {
     // Priority: 10
     // Stack Size: 512
     // TODO: Implement task logic
     TerminateTask();
   }

   const OsTaskConfig_t OsTaskConfig[] = {
     {
       .taskName = "Task_10ms",
       .taskPriority = 10,
       .stackSize = 512,
       .autostart = true,
     },
   };
   ```

---

## 🎯 Comparison: Arctic Studio vs AUTOSAR Configuration Studio

| Feature | Arctic Studio | AUTOSAR Config Studio |
|---------|--------------|---------------------|
| **Platform** | Eclipse-based Desktop | Web-based |
| **ARXML Editor** | ✅ GUI + Text | ✅ GUI + API |
| **BSW Configuration** | ✅ Full modules | ✅ Key modules (10+) |
| **RTE Generator** | ✅ Integrated | ✅ Web-based |
| **Communication Matrix** | ✅ Graphical | ✅ Table-based |
| **OS Configuration** | ✅ Full OSEK/VDX | ✅ Task configuration |
| **Code Generation** | ✅ C/C++ | ✅ C code |
| **Build Integration** | ✅ Make/CMake | ✅ Log viewer |
| **Debugging** | ✅ GDB integration | ✅ Log viewer |
| **Installation** | Complex | Single Python file |
| **Price** | Commercial | Open source |
| **Learning Curve** | Steep | Gentle |

---

## 📁 Generated Project Structure

```
projects/MyAUTOSARProject/
├── config/                      # ARXML Configuration Files
│   ├── EcuM.arxml              # ECU Manager config
│   ├── Os.arxml                # OS config
│   ├── Com.arxml               # Communication config
│   ├── CanIf.arxml             # CAN Interface config
│   ├── CanTp.arxml             # CAN Transport config
│   ├── Dcm.arxml               # Diagnostic config
│   ├── Dem.arxml               # Event Manager config
│   └── NvM.arxml               # Non-volatile Memory config
│
├── generated/                   # Generated Code
│   ├── Rte.h                   # RTE header file
│   ├── Rte_<Component>.c       # RTE implementation per component
│   ├── Com_Cfg.c               # COM configuration
│   ├── Os_Cfg.c                # OS configuration
│   └── *.c/h                   # Other generated files
│
└── build/                       # Build Artifacts
    └── (build outputs)
```

---

## 🔌 API Reference

### Status APIs

**GET /api/status**
```json
{
  "project_name": "MyAUTOSARProject",
  "total_modules": 10,
  "configured_modules": 3,
  "generated_modules": 2,
  "rte_components": 1,
  "rte_ports": 2,
  "can_messages": 3,
  "can_signals": 5,
  "os_tasks": 3
}
```

**GET /api/bsw_modules**
```json
{
  "EcuM": {
    "state": "CONFIGURED",
    "params": {
      "EcuMMainFunctionPeriod": 10,
      "EcuMRunMinimumDuration": 5000
    }
  },
  "Os": {
    "state": "GENERATED",
    "params": {...}
  }
}
```

### Configuration APIs

**POST /api/configure/ecum**
```json
{
  "EcuMMainFunctionPeriod": 10,
  "EcuMRunMinimumDuration": 5000
}
```

**POST /api/add_rte_component**
```json
{
  "name": "EngineControl",
  "type": "APPLICATION",
  "ports": [],
  "runnables": []
}
```

**POST /api/add_can_message**
```json
{
  "name": "EngineStatus",
  "id": 256,
  "cycle_time": 100,
  "dlc": 8,
  "sender": "ECU1",
  "receivers": ["ECU2"]
}
```

**POST /api/add_os_task**
```json
{
  "name": "Task_10ms",
  "priority": 10,
  "stack_size": 512,
  "autostart": true
}
```

### Generation APIs

**POST /api/generate/arxml**
```json
{
  "module": "EcuM"
}
```

**POST /api/generate/rte** - Generates RTE code

**POST /api/generate/com** - Generates COM config

**POST /api/generate/os** - Generates OS config

---

## 💡 Advanced Usage

### Custom Scripting

You can automate configuration using Python scripts:

```python
import requests

base_url = "http://localhost:9000"

# Configure EcuM
requests.post(f"{base_url}/api/configure/ecum", json={
    "EcuMMainFunctionPeriod": 10
})

# Add multiple CAN messages
messages = [
    {"name": "EngineStatus", "id": 0x100, "cycle_time": 100},
    {"name": "SensorData", "id": 0x200, "cycle_time": 50},
    {"name": "ActuatorCmd", "id": 0x300, "cycle_time": 20}
]

for msg in messages:
    requests.post(f"{base_url}/api/add_can_message", json=msg)

# Generate all configs
requests.post(f"{base_url}/api/generate/arxml", json={"module": "EcuM"})
requests.post(f"{base_url}/api/generate/com")
requests.post(f"{base_url}/api/generate/os")

print("Configuration complete!")
```

### Integration with Build System

```bash
# After configuration in Studio
cd projects/MyAUTOSARProject

# Copy generated files to classic-platform
cp generated/*.c ../../classic-platform/boards/myboard/
cp generated/*.h ../../classic-platform/boards/myboard/

# Build with classic-platform
cd ../../classic-platform
make BOARDDIR=myboard BDIR=myboard all
```

---

## 🎓 Learning Path

### Beginner (Day 1)
1. Run the Studio
2. Explore the interface
3. Configure one BSW module (EcuM)
4. Generate ARXML
5. View generated files

### Intermediate (Week 1)
1. Configure multiple BSW modules
2. Create RTE components
3. Build communication matrix
4. Configure OS tasks
5. Generate complete project

### Advanced (Month 1)
1. Automate with scripts
2. Integrate with classic-platform
3. Build for real hardware
4. Add custom modules
5. Extend the Studio

---

## 🔍 Troubleshooting

### Port 9000 Already in Use
```bash
lsof -ti:9000 | xargs kill -9
./run_studio.sh
```

### Generated Files Not Appearing
- Check build log for errors
- Verify write permissions
- Check `projects/` directory

### Module Configuration Not Saving
- Ensure you click "Configure & Generate"
- Check browser console for errors
- Verify API responses

---

## 🆚 When to Use Each Tool

### Use AUTOSAR Configuration Studio For:
- ✅ Quick prototyping
- ✅ Learning AUTOSAR
- ✅ Small to medium projects
- ✅ Web-based workflows
- ✅ Collaborative work (web UI)
- ✅ Automated scripting

### Use Arctic Studio For:
- ✅ Large enterprise projects
- ✅ Full AUTOSAR compliance
- ✅ Complex BSW stacks
- ✅ Safety-critical systems
- ✅ Commercial support needed

### Use Both:
- ✅ Start prototyping in Config Studio
- ✅ Export ARXML files
- ✅ Import to Arctic Studio for final production

---

## 📚 Resources

| Resource | Description |
|----------|-------------|
| [AUTOSAR_DEVELOPMENT_GUIDE.md](AUTOSAR_DEVELOPMENT_GUIDE.md) | Complete development workflow |
| [BSW_MODULE_REFERENCE.md](BSW_MODULE_REFERENCE.md) | BSW module details |
| [classic-platform/](classic-platform/) | Production AUTOSAR platform |
| [autosar_simulator/](autosar_simulator/) | Working ECU simulator |

---

## 🎉 Summary

AUTOSAR Configuration Studio provides:

✅ **Web-based interface** (no installation complexity)
✅ **ARXML generation** (compatible with Arctic Studio)
✅ **BSW configuration** (10+ modules)
✅ **RTE code generation** (standard AUTOSAR APIs)
✅ **Communication matrix** (CAN/LIN support)
✅ **OS task configuration** (OSEK/VDX compatible)
✅ **Build integration** (log viewer, file tracking)
✅ **Debug output** (real-time messages)
✅ **Project management** (status dashboard)
✅ **API access** (scriptable automation)

**Start using it now:**
```bash
cd /Users/deopalindra/Documents/LLD/AUTOSAR/autosar_studio
./run_studio.sh
```

**Open:** http://localhost:9000

**Experience modern AUTOSAR development! 🎨⚙️🚀**
