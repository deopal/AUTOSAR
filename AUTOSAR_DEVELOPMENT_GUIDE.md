# AUTOSAR Development Guide
## Complete Guide for Software Component Development, HAL Configuration, ARXML, RTE, and BSW Integration

This guide provides comprehensive instructions for developing complete AUTOSAR applications using the classic-platform project.

---

## Table of Contents

1. [AUTOSAR Architecture Overview](#autosar-architecture-overview)
2. [Development Workflow](#development-workflow)
3. [Software Component (SWC) Development](#software-component-swc-development)
4. [Hardware Abstraction Layer (HAL) Configuration](#hardware-abstraction-layer-hal-configuration)
5. [ARXML Configuration](#arxml-configuration)
6. [Runtime Environment (RTE) Generation](#runtime-environment-rte-generation)
7. [Base Software (BSW) Integration](#base-software-bsw-integration)
8. [Complete Integration Example](#complete-integration-example)
9. [Build and Deploy](#build-and-deploy)

---

## AUTOSAR Architecture Overview

### Layered Architecture

```
┌─────────────────────────────────────────────────────┐
│         Application Layer (SWC)                     │
│  - Software Components                              │
│  - Application Logic                                │
└──────────────────┬──────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────┐
│      Runtime Environment (RTE)                      │
│  - Component Communication                          │
│  - Port Mapping                                     │
└──────────────────┬──────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────┐
│      Base Software (BSW)                            │
│  ┌────────────────────────────────────────────────┐ │
│  │ Services Layer                                 │ │
│  │ - System, Memory, Communication, Diagnostic    │ │
│  └──────────────────┬─────────────────────────────┘ │
│  ┌──────────────────▼─────────────────────────────┐ │
│  │ ECU Abstraction Layer                          │ │
│  │ - CanIf, FrIf, EthIf, etc.                    │ │
│  └──────────────────┬─────────────────────────────┘ │
│  ┌──────────────────▼─────────────────────────────┐ │
│  │ MCAL (Microcontroller Abstraction Layer)      │ │
│  │ - CAN, SPI, ADC, PWM Drivers                  │ │
│  └────────────────────────────────────────────────┘ │
└──────────────────┬──────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────┐
│         Microcontroller Hardware                    │
└─────────────────────────────────────────────────────┘
```

### Key Directories

```
classic-platform/
├── communication/       # Communication Stack (33 modules)
├── diagnostic/         # Diagnostic modules (Dcm, Dem, FiM, etc.)
├── drivers/           # MCAL drivers (CAN, SPI, Flash, etc.)
├── memory/            # Memory management (NvM, Fee, Ea)
├── system/            # System services (EcuM, Os, StbM)
├── safety_security/   # WdgM, E2E protection
├── boards/            # 45+ board configurations
├── include/rte/       # RTE interface files
└── scripts/           # Build and generation scripts
```

---

## Development Workflow

### Complete AUTOSAR Development Process

```
┌──────────────────────────┐
│ 1. Define System         │
│    Architecture          │
│    (ARXML)              │
└────────────┬─────────────┘
             │
┌────────────▼─────────────┐
│ 2. Generate Code         │
│    (gen_buffer.py)       │
└────────────┬─────────────┘
             │
┌────────────▼─────────────┐
│ 3. Configure BSW         │
│    Modules               │
└────────────┬─────────────┘
             │
┌────────────▼─────────────┐
│ 4. Develop SWCs          │
│    (Application)         │
└────────────┬─────────────┘
             │
┌────────────▼─────────────┐
│ 5. Generate RTE          │
│    (RTE files)           │
└────────────┬─────────────┘
             │
┌────────────▼─────────────┐
│ 6. Build Complete        │
│    System                │
└────────────┬─────────────┘
             │
┌────────────▼─────────────┐
│ 7. Test & Debug          │
│    (Simulator/Hardware)  │
└────────────┬─────────────┘
             │
┌────────────▼─────────────┐
│ 8. Deploy to Target      │
│    ECU                   │
└──────────────────────────┘
```

---

## Software Component (SWC) Development

### SWC Structure

A Software Component consists of:
- **Runnables**: Periodic or event-triggered functions
- **Ports**: Interfaces for communication (Sender/Receiver or Client/Server)
- **Internal Behavior**: Implementation logic

### RTE Interface Files

Location: `include/rte/`

**Available RTE Types:**
- `Rte_ComM_Type.h` - Communication Manager types
- `Rte_Dcm_Type.h` - Diagnostic Communication Manager types
- `Rte_Dem_Type.h` - Diagnostic Event Manager types
- `Rte_EcuM_Type.h` - ECU Manager types
- `Rte_FiM_Type.h` - Function Inhibition Manager types
- `Rte_NvM_Type.h` - Non-Volatile Memory types
- `Rte_StbM_Type.h` - Time Base Manager types
- `Rte_WdgM_Type.h` - Watchdog Manager types

### Example SWC Implementation

```c
/**
 * File: MySwc.c
 * Application Software Component Example
 */

#include "Rte_MySwc.h"
#include "Rte_Type.h"

/* Runnable: Executed every 10ms */
void MySwc_10ms_Runnable(void) {
    uint16 sensorValue;
    uint8 status;

    /* Read from sensor via RTE */
    status = Rte_Read_SensorPort_Value(&sensorValue);

    if (status == RTE_E_OK) {
        /* Process sensor data */
        uint16 processedValue = sensorValue * 2;

        /* Write to actuator via RTE */
        Rte_Write_ActuatorPort_Value(processedValue);
    }
}

/* Initialization Runnable */
void MySwc_Init(void) {
    /* Initialize component state */
}
```

### SWC Integration with RTE

**RTE Main Interface:** `include/rte/Rte_Main.h`

```c
#include "Rte_Main.h"

void main(void) {
    /* Start RTE */
    Rte_Start();

    /* Application main loop */
    while(1) {
        /* RTE handles runnable scheduling */
    }

    /* Stop RTE */
    Rte_Stop();
}
```

---

## Hardware Abstraction Layer (HAL) Configuration

### MCAL Drivers Available

Location: `drivers/`

| Driver | Module | Description |
|--------|--------|-------------|
| CAN | CanTrcv | CAN Transceiver |
| FlexRay | Fr | FlexRay Driver |
| Flash | Fls | Flash Memory Driver |
| EEPROM | Eep | EEPROM Driver |
| Watchdog | Wdg | Watchdog Driver |
| ADC | Adc | Analog-Digital Converter |
| PWM | Pwm | Pulse Width Modulation |
| SPI | Spi | Serial Peripheral Interface |
| ICU | Icu | Input Capture Unit |

### Board Configuration

Location: `boards/<board-name>/config/`

**Configuration Files Pattern:**
- `<Module>_Cfg.h` - Module configuration header
- `<Module>_Cfg.c` - Module configuration implementation
- `<Module>_LCfg.c` - Link-time configuration

### Example: CAN Driver Configuration

**File: `boards/mpc5516it/config/Can_Cfg.h`**

```c
#ifndef CAN_CFG_H_
#define CAN_CFG_H_

/* Number of CAN controllers */
#define CAN_NUMBER_OF_CONTROLLERS  2

/* CAN Hardware Object Handles */
#define CAN_HTH_STANDARD_TX   0
#define CAN_HRH_STANDARD_RX   1

/* CAN Controller IDs */
#define CAN_CTRL_A  0
#define CAN_CTRL_B  1

/* Baudrate Configuration */
#define CAN_BAUDRATE_500KBPS  500

#endif /* CAN_CFG_H_ */
```

**File: `boards/mpc5516it/config/Can_Cfg.c`**

```c
#include "Can.h"
#include "Can_Cfg.h"

/* CAN Controller Configuration */
const Can_ControllerConfigType Can_ControllerConfigData[] = {
    {
        .CanControllerId = CAN_CTRL_A,
        .CanControllerBaudRate = CAN_BAUDRATE_500KBPS,
        .CanControllerPropSeg = 5,
        .CanControllerSeg1 = 3,
        .CanControllerSeg2 = 2,
    },
    {
        .CanControllerId = CAN_CTRL_B,
        .CanControllerBaudRate = CAN_BAUDRATE_500KBPS,
        .CanControllerPropSeg = 5,
        .CanControllerSeg1 = 3,
        .CanControllerSeg2 = 2,
    }
};

/* Main CAN Configuration */
const Can_ConfigType Can_Config = {
    .CanController = Can_ControllerConfigData,
    .CanControllerCount = CAN_NUMBER_OF_CONTROLLERS,
};
```

### Creating a New Board Configuration

1. **Copy Template:**
```bash
cd classic-platform/boards
cp -r generic my_custom_board
cd my_custom_board
```

2. **Edit `build_config.mk`:**
```makefile
# Board name
BOARDNAME = my_custom_board

# MCU Selection
CFG_MCU = MPC5516

# Architecture
ARCH = ppc

# Compiler
CROSS_COMPILE = powerpc-eabi/bin/powerpc-eabi-

# Enabled modules
MOD_USE += CAN SPI ADC PWM
```

3. **Configure Hardware:**
Edit files in `config/` directory for each enabled module.

---

## ARXML Configuration

### ARXML Overview

ARXML (AUTOSAR XML) files define:
- System architecture
- Software components
- Communication matrices
- ECU configuration
- BSW module parameters

### Code Generation from ARXML

**Tool:** `scripts/CLIGeneration/gen_buffer.py`

### Register ARXML Files

```bash
cd classic-platform/scripts/CLIGeneration

# Register ARXML files for code generation
python gen_buffer.py register \
    --project MyECU \
    --arxml /path/to/system.arxml \
    --arxml /path/to/components.arxml
```

### Generate Code from ARXML

```bash
# Generate C/H configuration files
python gen_buffer.py generate \
    --project MyECU \
    --output ../../boards/my_custom_board/config
```

**Generated Files:**
- `<Module>_Cfg.h` - Configuration headers
- `<Module>_Cfg.c` - Configuration data structures
- `<Module>_LCfg.c` - Link-time configuration
- `Rte_*.h` - RTE interface files

### ARXML Generation Workflow

```
┌─────────────────────────────────────┐
│ External ARXML Tool                 │
│ (e.g., SystemDesk, DaVinci)        │
└───────────────┬─────────────────────┘
                │
                ▼
┌─────────────────────────────────────┐
│ ARXML Files                         │
│ - System.arxml                      │
│ - SWC.arxml                         │
│ - BSW.arxml                         │
└───────────────┬─────────────────────┘
                │
                ▼
┌─────────────────────────────────────┐
│ gen_buffer.py (register)            │
│ Stores ARXML references             │
└───────────────┬─────────────────────┘
                │
                ▼
┌─────────────────────────────────────┐
│ Eclipse/ArcGen (generate)           │
│ Code generation engine              │
└───────────────┬─────────────────────┘
                │
                ▼
┌─────────────────────────────────────┐
│ Generated C/H Files                 │
│ Ready for compilation               │
└─────────────────────────────────────┘
```

### Manual Configuration (Without ARXML)

For learning or prototyping, you can manually create configuration files:

1. Copy from `boards/generic/config/`
2. Modify parameters for your hardware
3. Build directly without ARXML generation

---

## Runtime Environment (RTE) Generation

### RTE Purpose

The RTE provides:
- **Abstraction**: SWCs don't directly call BSW
- **Port Communication**: Sender/Receiver and Client/Server patterns
- **Mode Management**: ECU mode transitions
- **Memory Mapping**: Proper placement of variables

### RTE Files Location

- **Include:** `include/rte/`
- **Main Interface:** `Rte_Main.h`
- **Type Definitions:** `Rte_<Module>_Type.h`
- **Memory Mapping:** `Rte_MemMap.h`

### RTE API Pattern

**Sender-Receiver Communication:**
```c
/* Write data to port */
Std_ReturnType Rte_Write_<P>_<O>_<D>(DataType value);

/* Read data from port */
Std_ReturnType Rte_Read_<P>_<I>_<D>(DataType* value);
```

**Client-Server Communication:**
```c
/* Call server operation */
Std_ReturnType Rte_Call_<P>_<O>(ParamType param);
```

**Mode Management:**
```c
/* Get current mode */
Std_ReturnType Rte_Mode_<P>_<M>(ModeType* mode);

/* Switch mode */
Std_ReturnType Rte_Switch_<P>_<M>(ModeType mode);
```

### RTE Integration Example

```c
/* Include RTE headers */
#include "Rte_Main.h"
#include "Rte_Type.h"

/* Initialize RTE */
void RTE_Init(void) {
    /* Called before Rte_Start() */
}

/* Start RTE */
void Application_Start(void) {
    Rte_Start();
    /* RTE is now running, runnables will execute */
}

/* Stop RTE */
void Application_Stop(void) {
    Rte_Stop();
}
```

### Memory Mapping

**Tool:** `scripts/memmap.py`

Generates memory sections for:
- RTE variables (INIT, CLEARED, POWER_ON_INIT)
- Calibration parameters
- SWC partitions
- BSW module sections

**Usage:**
```bash
cd classic-platform/scripts
python memmap.py \
    --board mpc5516it \
    --output ../boards/mpc5516it/memory.ldf
```

---

## Base Software (BSW) Integration

### BSW Module Categories

#### 1. Communication Stack (33 modules)

Location: `communication/`

**Transport Layer:**
- `CanTp/` - CAN Transport Protocol
- `FrTp/` - FlexRay Transport Protocol
- `J1939Tp/` - J1939 Transport Protocol
- `LinTp/` - LIN Transport Protocol

**Network Management:**
- `CanNm/` - CAN Network Management
- `FrNm/` - FlexRay Network Management
- `ComM/` - Communication Manager
- `CanSM/` - CAN State Manager
- `FrSM/` - FlexRay State Manager
- `LinSM/` - LIN State Manager
- `UdpNm/` - UDP Network Management

**Interface Layer:**
- `CanIf/` - CAN Interface
- `FrIf/` - FlexRay Interface
- `EthIf/` - Ethernet Interface
- `LinIf/` - LIN Interface

**Routing:**
- `PduR/` - PDU Router (central routing)
- `IpduM/` - I-PDU Multiplexer

**Higher Layer:**
- `Com/` - AUTOSAR COM
- `DoIP/` - Diagnostics over IP
- `SoAd/` - Socket Adaptor
- `TcpIp/` - TCP/IP stack
- `SecOC/` - Secure Onboard Communication

**Network Stack:**
- `lwip-2.0.3/` - Lightweight IP stack

#### 2. Diagnostic Stack (8 modules)

Location: `diagnostic/`

- `Dcm/` - Diagnostic Communication Manager
- `Dem/` - Diagnostic Event Manager
- `Det/` - Development Error Tracer
- `FiM/` - Function Inhibition Manager
- `Dlt/` - Diagnostic Log and Trace

#### 3. Memory Stack (7 modules)

Location: `memory/`

- `NvM/` - Non-Volatile Memory Manager
- `Fee/` - Flash EEPROM Emulation
- `Ea/` - EEPROM Abstraction
- `MemIf/` - Memory Abstraction Interface
- `RamTst/` - RAM Test

#### 4. System Services (10 modules)

Location: `system/`

- `EcuM/` - ECU State Manager
- `Os/` - Operating System
- `StbM/` - Synchronized Time-Base Manager
- `SchM/` - BSW Scheduler

#### 5. Safety & Security (3 modules)

Location: `safety_security/`

- `WdgM/` - Watchdog Manager
- `WdgIf/` - Watchdog Interface
- `SafeLib/` - CRC and E2E protection

### Enabling BSW Modules

**File:** `boards/<board>/build_config.mk`

```makefile
# Enable modules
MOD_USE += CANIF CANTP COM PDUR DCM DEM NVM ECUM

# Module configuration
CFG_CANIF = y
CFG_CANTP = y
CFG_COM = y
CFG_PDUR = y
CFG_DCM = y
CFG_DEM = y
CFG_NVM = y
CFG_ECUM = y
```

### Module Configuration Pattern

Each module requires:

1. **Configuration Header** (`<Module>_Cfg.h`)
```c
#define <MODULE>_VERSION_INFO_API     STD_ON
#define <MODULE>_DEV_ERROR_DETECT     STD_ON
#define <MODULE>_MAX_CHANNELS         4
```

2. **Configuration Data** (`<Module>_Cfg.c`)
```c
const <Module>_ConfigType <Module>_Config = {
    .param1 = value1,
    .param2 = value2,
};
```

3. **Link Configuration** (`<Module>_LCfg.c`)
```c
const <Module>_LConfigType <Module>_LConfig[] = {
    /* Runtime configuration */
};
```

### BSW Module Dependencies

Example: Complete communication stack

```
Application SWC
    ↓
  [RTE]
    ↓
  [COM] ← Communication signals
    ↓
 [PDUR] ← PDU routing
    ↓
[CANTP] ← Transport protocol
    ↓
[CANIF] ← Interface abstraction
    ↓
 [CAN] ← MCAL driver
    ↓
Hardware
```

---

## Complete Integration Example

### Example: Building a Complete ECU Application

This example demonstrates integrating all layers for a real ECU application.

#### Step 1: Define System Architecture

**Project:** Engine Control Unit (ECU)
**Requirements:**
- Read engine sensors (Temperature, RPM)
- Control fuel injection
- Communicate via CAN
- Store calibration in NvM
- Diagnostic support (UDS)

#### Step 2: Select Board and Modules

```bash
cd classic-platform/boards
cp -r generic engine_ecu
cd engine_ecu
```

**Edit `build_config.mk`:**
```makefile
# Board configuration
BOARDNAME = engine_ecu
CFG_MCU = MPC5516
ARCH = ppc

# Enable BSW modules
MOD_USE += CAN CANIF CANTP COM PDUR
MOD_USE += DCM DEM DET
MOD_USE += NVM FEE FLS
MOD_USE += ECUM OS
MOD_USE += ADC PWM
```

#### Step 3: Configure Hardware (MCAL)

**ADC Configuration** (`config/Adc_Cfg.h`):
```c
/* ADC Channels */
#define ADC_CH_TEMP_SENSOR    0
#define ADC_CH_RPM_SENSOR     1

#define ADC_NBR_OF_CHANNELS   2
```

**PWM Configuration** (`config/Pwm_Cfg.h`):
```c
/* PWM Channels */
#define PWM_CH_FUEL_INJECTOR  0

#define PWM_NBR_OF_CHANNELS   1
```

#### Step 4: Configure Communication

**CAN Configuration** (`config/Can_Cfg.c`):
```c
const Can_ConfigType Can_Config = {
    .CanController = {
        {
            .CanControllerId = 0,
            .CanControllerBaudRate = 500, /* 500 kbps */
        }
    },
    .CanControllerCount = 1,
};
```

**COM Configuration** (`config/Com_Cfg.c`):
```c
/* COM Signals */
const ComSignal_type ComSignal[] = {
    {
        .ComHandleId = COM_SIG_ENGINE_TEMP,
        .ComIPduHandleId = COM_IPDU_ENGINE_STATUS,
        .ComBitPosition = 0,
        .ComBitSize = 8,
        .ComSignalType = UINT8,
    },
    {
        .ComHandleId = COM_SIG_ENGINE_RPM,
        .ComIPduHandleId = COM_IPDU_ENGINE_STATUS,
        .ComBitPosition = 8,
        .ComBitSize = 16,
        .ComSignalType = UINT16,
    },
};
```

#### Step 5: Implement Application Software Components

**File:** `engine_ecu/swc/EngineControl_Swc.c`

```c
#include "Rte_EngineControl.h"
#include "Adc.h"
#include "Pwm.h"
#include "Com.h"

/* Global variables */
static uint8 engineTemp = 0;
static uint16 engineRPM = 0;

/* Runnable: Read Sensors (10ms) */
void EngineControl_ReadSensors(void) {
    /* Read temperature from ADC */
    Adc_StartGroupConversion(ADC_GROUP_SENSORS);
    Adc_ReadGroup(ADC_GROUP_SENSORS, &adcValues);

    engineTemp = (uint8)adcValues[ADC_CH_TEMP_SENSOR];
    engineRPM = (uint16)adcValues[ADC_CH_RPM_SENSOR];

    /* Send via COM */
    Com_SendSignal(COM_SIG_ENGINE_TEMP, &engineTemp);
    Com_SendSignal(COM_SIG_ENGINE_RPM, &engineRPM);
}

/* Runnable: Control Fuel Injection (10ms) */
void EngineControl_ControlFuel(void) {
    uint16 duty;

    /* Calculate fuel injection duty cycle based on RPM */
    if (engineRPM < 1000) {
        duty = 20; /* Idle */
    } else if (engineRPM < 3000) {
        duty = 50; /* Normal */
    } else {
        duty = 80; /* High load */
    }

    /* Set PWM duty cycle */
    Pwm_SetDutyCycle(PWM_CH_FUEL_INJECTOR, duty);
}

/* Initialization */
void EngineControl_Init(void) {
    /* Initialize ADC */
    Adc_Init(&Adc_Config);
    Adc_SetupResultBuffer(ADC_GROUP_SENSORS, adcValues);

    /* Initialize PWM */
    Pwm_Init(&Pwm_Config);
    Pwm_SetPeriodAndDuty(PWM_CH_FUEL_INJECTOR, 1000, 0);
}
```

#### Step 6: Configure ECU Manager

**File:** `config/EcuM_Cfg.c`

```c
const EcuM_ConfigType EcuM_Config = {
    .EcuMDefaultShutdownTarget = ECUM_STATE_OFF,
    .EcuMDefaultSleepMode = ECUM_SLEEP_MODE_NONE,

    /* Initialization order */
    .EcuMDriverInitListOne = {
        Mcu_Init,
        Port_Init,
        Dio_Init,
        Can_Init,
        Adc_Init,
        Pwm_Init,
    },

    .EcuMDriverInitListTwo = {
        CanIf_Init,
        CanTp_Init,
        Com_Init,
        PduR_Init,
        Dcm_Init,
        Dem_Init,
        NvM_Init,
    },
};
```

#### Step 7: Main Application

**File:** `engine_ecu/main.c`

```c
#include "Rte_Main.h"
#include "EcuM.h"
#include "Os.h"

void main(void) {
    /* ECU Manager initialization */
    EcuM_Init();

    /* Start RTE */
    Rte_Start();

    /* Start OS */
    StartOS(OSDEFAULTAPPMODE);

    /* Should never reach here */
    while(1);
}

/* OS Task: Periodic 10ms */
TASK(Task_10ms) {
    /* Execute SWC runnables */
    EngineControl_ReadSensors();
    EngineControl_ControlFuel();

    /* COM main function */
    Com_MainFunctionTx();
    Com_MainFunctionRx();

    /* Terminate task */
    TerminateTask();
}
```

#### Step 8: Build Configuration

```bash
cd classic-platform

# Build for engine ECU
make BOARDDIR=engine_ecu \
     CROSS_COMPILE=powerpc-eabi/bin/powerpc-eabi- \
     BDIR=engine_ecu \
     all

# Output: engine_ecu/obj_engine_ecu/engine_ecu.elf
```

---

## Build and Deploy

### Build System

**Main Makefile:** `classic-platform/makefile`

### Build Commands

```bash
# Standard build
make BOARDDIR=<board> \
     CROSS_COMPILE=<compiler-prefix> \
     BDIR=<application-dir> \
     all

# Clean specific board
make BOARDDIR=<board> \
     BDIR=<application-dir> \
     clean

# Clean everything
make clean_all

# Verbose build
make BOARDDIR=<board> \
     BDIR=<application-dir> \
     VERBOSE=y \
     all
```

### Supported Toolchains

| Toolchain | CROSS_COMPILE Value |
|-----------|---------------------|
| GNU GCC (PowerPC) | `powerpc-eabi/bin/powerpc-eabi-` |
| GNU GCC (ARM) | `arm-none-eabi/bin/arm-none-eabi-` |
| IAR | `icc<arch>` |
| Green Hills | `<arch>-ghs-` |
| DIAB | `dcc` |

### Deployment

#### Flash to Hardware

**Using TRACE32 Debugger:**
```bash
# Start T32
cd tools/t32
./t32mppc -c config.t32

# In T32 GUI, load script:
do flash.cmm
```

**Flash Script (`flash.cmm`):**
```
; Reset and connect
SYStem.RESet
SYStem.CPU MPC5516
SYStem.Up

; Program Flash
FLASH.ReProgram ALL
Data.LOAD.Elf engine_ecu.elf
FLASH.ReProgram off

; Reset and run
SYStem.Option.WATCHDOG OFF
Go
```

#### Deploy to Simulator

```bash
# GNU/Linux simulator
make BOARDDIR=gnulinux \
     BDIR=engine_ecu \
     all

./engine_ecu/obj_gnulinux/engine_ecu
```

---

## Advanced Topics

### Memory Optimization

**Check Memory Usage:**
```bash
powerpc-eabi-size engine_ecu.elf
```

**Optimize Configuration:**
- Reduce buffer sizes in module configs
- Disable unused features (DEV_ERROR_DETECT)
- Use link-time optimization (-flto)

### Debugging

**GDB Remote Debugging:**
```bash
# Start GDB server (T32/OpenOCD)
# Connect GDB
powerpc-eabi-gdb engine_ecu.elf
(gdb) target remote localhost:20000
(gdb) load
(gdb) break main
(gdb) continue
```

### Testing

**Unit Testing:**
- Use `testCommon/` framework
- Create test cases for SWCs

**Integration Testing:**
- Test in simulator first
- Use CANoe/CANalyzer for CAN testing

---

## Quick Reference

### Key Files

| File | Purpose |
|------|---------|
| `boards/<board>/build_config.mk` | Board and module selection |
| `boards/<board>/config/*_Cfg.h` | Module parameters |
| `boards/<board>/config/*_Cfg.c` | Module configuration data |
| `include/rte/Rte_Main.h` | RTE main interface |
| `scripts/CLIGeneration/gen_buffer.py` | ARXML code generation |

### Common Commands

```bash
# List available boards
ls classic-platform/boards/

# List available modules
cat classic-platform/boards/build_config_bsw.mk

# Get build help
make help

# Check dependencies
make BOARDDIR=<board> BDIR=<dir> show_build
```

---

## Troubleshooting

### Build Errors

**Error: "No such board"**
- Check board name: `ls boards/`
- Verify BOARDDIR spelling

**Error: "CROSS_COMPILE not set"**
- Export toolchain path
- Or specify in command: `CROSS_COMPILE=...`

**Error: "Module not found"**
- Check MOD_USE in `build_config.mk`
- Verify module exists: `ls communication/ diagnostic/ drivers/`

### Runtime Errors

**DET Errors:**
- Check module configurations
- Verify initialization order in EcuM

**Communication Errors:**
- Check CAN baudrate matches network
- Verify signal IDs in COM configuration

---

## Summary

You now have a complete AUTOSAR development environment with:

✅ Software Component development structure
✅ Hardware Abstraction Layer configuration
✅ ARXML-based code generation workflow
✅ Runtime Environment integration
✅ Base Software module integration
✅ Complete build and deployment system

**Next Steps:**
1. Choose a target board from `boards/`
2. Configure required BSW modules
3. Develop your application SWCs
4. Build and test in simulator
5. Deploy to hardware

For more information, see:
- [SIMULATION_GUIDE.md](SIMULATION_GUIDE.md) - Simulation options
- [README.md](README.md) - Project overview
- Dashboard at http://localhost:8080 - Interactive documentation
