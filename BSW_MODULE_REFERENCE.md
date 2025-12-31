# AUTOSAR Base Software (BSW) Module Reference

Complete reference for all 60+ BSW modules available in the AUTOSAR classic-platform.

---

## Communication Stack (33 Modules)

### Transport Layer

| Module | Location | Description | Key Files |
|--------|----------|-------------|-----------|
| **CanTp** | `communication/CanTp/` | CAN Transport Protocol (ISO 15765-2) | `CanTp.c`, `CanTp_Cfg.h` |
| **FrTp** | `communication/FrTp/` | FlexRay Transport Protocol | `FrTp.c`, `FrTp_Cfg.h` |
| **J1939Tp** | `communication/J1939Tp/` | J1939 Transport Protocol (SAE J1939-21) | `J1939Tp.c` |
| **LinTp** | `communication/LinTp/` | LIN Transport Protocol | `LinTp.c`, `LinTp_Cfg.h` |

### Network Management

| Module | Location | Description | Key Files |
|--------|----------|-------------|-----------|
| **CanNm** | `communication/CanNm/` | CAN Network Management | `CanNm.c`, `CanNm_Cfg.h` |
| **FrNm** | `communication/FrNm/` | FlexRay Network Management | `FrNm.c`, `FrNm_Cfg.h` |
| **ComM** | `communication/ComM/` | Communication Manager | `ComM.c`, `ComM_Cfg.h` |
| **CanSM** | `communication/CanSM/` | CAN State Manager | `CanSM.c`, `CanSM_Cfg.h` |
| **FrSM** | `communication/FrSM/` | FlexRay State Manager | `FrSM.c` |
| **LinSM** | `communication/LinSM/` | LIN State Manager | `LinSM.c` |
| **EthSM** | `communication/EthSM/` | Ethernet State Manager | `EthSM.c` |
| **UdpNm** | `communication/UdpNm/` | UDP Network Management | `UdpNm.c` |
| **OsekNm** | `communication/OsekNm/` | OSEK Network Management | `OsekNm.c` |

### Interface Layer

| Module | Location | Description | Key Files |
|--------|----------|-------------|-----------|
| **CanIf** | `communication/CanIf/` | CAN Interface | `CanIf.c`, `CanIf_Cfg.h` |
| **FrIf** | `communication/FrIf/` | FlexRay Interface | `FrIf.c`, `FrIf_Cfg.h` |
| **LinIf** | `communication/LinIf/` | LIN Interface | `LinIf.c`, `LinIf_Cfg.h` |
| **EthIf** | `communication/EthIf/` | Ethernet Interface | `EthIf.c` |

### PDU Routing

| Module | Location | Description | Key Files |
|--------|----------|-------------|-----------|
| **PduR** | `communication/PduR/` | PDU Router (Central routing) | `PduR.c`, `PduR_Cfg.h` |
| **IpduM** | `communication/IpduM/` | I-PDU Multiplexer | `IpduM.c` |
| **LdCom** | `communication/LdCom/` | Large Data COM | `LdCom.c` |

### Higher Layer Protocols

| Module | Location | Description | Key Files |
|--------|----------|-------------|-----------|
| **Com** | `communication/Com/` | AUTOSAR COM (Signals, I-PDUs) | `Com.c`, `Com_Cfg.h` |
| **DoIP** | `communication/DoIP/` | Diagnostics over IP (ISO 13400) | `DoIP.c` |
| **SoAd** | `communication/SoAd/` | Socket Adaptor | `SoAd.c` |
| **TcpIp** | `communication/TcpIp/` | TCP/IP Stack | `TcpIp.c` |
| **SecOC** | `communication/SecOC/` | Secure Onboard Communication | `SecOC.c` |
| **SD** | `communication/SD/` | Service Discovery (SOME/IP-SD) | `SD.c` |
| **Xcp** | `communication/Xcp/` | Universal Measurement & Calibration | `Xcp.c`, `Xcp_Cfg.h` |

### Network Stack

| Module | Location | Description | Key Files |
|--------|----------|-------------|-----------|
| **lwIP** | `communication/lwip-2.0.3/` | Lightweight IP stack | Multiple files |
| **EthTrcv** | `communication/EthTrcv/` | Ethernet Transceiver | `EthTrcv.c` |
| **EthTSyn** | `communication/EthTSyn/` | Ethernet Time Synchronization | `EthTSyn.c` |

---

## Diagnostic Stack (8 Modules)

| Module | Location | Description | Key Files |
|--------|----------|-------------|-----------|
| **Dcm** | `diagnostic/Dcm/` | Diagnostic Communication Manager (UDS) | `Dcm.c`, `Dcm_Cfg.h`, `Dcm_Dsl.c`, `Dcm_Dsd.c`, `Dcm_Dsp.c` |
| **Dem** | `diagnostic/Dem/` | Diagnostic Event Manager | `Dem.c`, `Dem_Cfg.h`, `Dem_LCfg.c` |
| **Det** | `diagnostic/Det/` | Development Error Tracer | `Det.c` |
| **FiM** | `diagnostic/FiM/` | Function Inhibition Manager | `FiM.c`, `FiM_Cfg.h` |
| **Dlt** | `diagnostic/Dlt/` | Diagnostic Log and Trace (AUTOSAR 4.x) | `Dlt.c` |
| **DltUartCom** | `diagnostic/DltUartCom/` | DLT UART Communication | `DltUartCom.c` |

---

## Memory Stack (7 Modules)

| Module | Location | Description | Key Files |
|--------|----------|-------------|-----------|
| **NvM** | `memory/NvM/` | Non-Volatile Memory Manager | `NvM.c`, `NvM_Cfg.h` |
| **Fee** | `memory/Fee/` | Flash EEPROM Emulation | `Fee.c`, `Fee_Cfg.h` |
| **Ea** | `memory/Ea/` | EEPROM Abstraction | `Ea.c`, `Ea_Cfg.h` |
| **MemIf** | `memory/MemIf/` | Memory Abstraction Interface | `MemIf.c` |
| **RamTst** | `memory/RamTst/` | RAM Test | `RamTst.c` |

---

## System Services (10 Modules)

| Module | Location | Description | Key Files |
|--------|----------|-------------|-----------|
| **EcuM** | `system/EcuM/` | ECU State Manager | `EcuM.c`, `EcuM_Cfg.h`, `EcuM_Fixed.c`, `EcuM_Flexible.c` |
| **Os** | `system/Os/` | Operating System (RTOS) | Multiple files |
| **StbM** | `system/StbM/` | Synchronized Time-Base Manager | `StbM.c` |
| **SchM** | `system/SchM/` | BSW Scheduler Manager | `SchM.c` |
| **Cal** | `system/Cal/` | Calibration Module | `Cal.c` |

---

## Safety & Security (3 Modules)

| Module | Location | Description | Key Files |
|--------|----------|-------------|-----------|
| **WdgM** | `safety_security/WdgM/` | Watchdog Manager | `WdgM.c`, `WdgM_Cfg.h` |
| **WdgIf** | `safety_security/WdgIf/` | Watchdog Interface | `WdgIf.c` |
| **SafeLib** | `safety_security/SafeLib/` | Safety Library (CRC, E2E) | `Crc.c`, `E2E.c` |

---

## MCAL Drivers (25+ Modules)

Located in: `drivers/`

| Driver | Description | Variants |
|--------|-------------|----------|
| **Can** | CAN Driver | Multiple MCU variants |
| **CanTrcv** | CAN Transceiver | TJA1145, Generic |
| **Fr** | FlexRay Driver | MFR4310, Generic |
| **Fls** | Flash Driver | SST25xx, Generic |
| **Eep** | EEPROM Driver | Generic |
| **Wdg** | Watchdog Driver | Generic |
| **Adc** | ADC Driver | MCU-specific |
| **Pwm** | PWM Driver | MCU-specific |
| **Spi** | SPI Driver | MCU-specific |
| **Dio** | Digital I/O | MCU-specific |
| **Port** | Port Driver | MCU-specific |
| **Gpt** | GPT Timer | MCU-specific |
| **Icu** | Input Capture | MCU-specific |
| **Mcu** | MCU Driver | MCU-specific |

---

## Module Dependencies

### Typical Communication Stack

```
Application (SWC)
    ↓
  [COM] ← Signals & I-PDUs
    ↓
 [PDUR] ← Central routing
    ↓
[CANTP] ← ISO-TP segmentation
    ↓
[CANIF] ← Hardware abstraction
    ↓
 [CAN] ← MCAL driver
    ↓
Hardware
```

### Typical Diagnostic Stack

```
Tester Tool (UDS)
    ↓
  [DCM] ← Diagnostic services
    ↓
  [DEM] ← Event storage
    ↓
  [NVM] ← Persistent storage
    ↓
  [FEE] ← Flash emulation
    ↓
  [FLS] ← Flash driver
    ↓
Hardware
```

---

## Configuration Pattern

Each BSW module follows this pattern:

### 1. Configuration Header (`<Module>_Cfg.h`)

Defines compile-time parameters:
```c
#define <MODULE>_VERSION_INFO_API     STD_ON
#define <MODULE>_DEV_ERROR_DETECT     STD_ON
#define <MODULE>_MAX_CHANNELS         4
```

### 2. Configuration Data (`<Module>_Cfg.c`)

Defines configuration structures:
```c
const <Module>_ConfigType <Module>_Config = {
    .parameter1 = value1,
    .parameter2 = value2,
};
```

### 3. Link Configuration (`<Module>_LCfg.c`)

Defines link-time/runtime configuration:
```c
const <Module>_LConfigType <Module>_LConfig[] = {
    /* Runtime configuration data */
};
```

---

## Common Module APIs

### Initialization
```c
void <Module>_Init(const <Module>_ConfigType* ConfigPtr);
```

### Main Function
```c
void <Module>_MainFunction(void);
```

### Get Version Info
```c
void <Module>_GetVersionInfo(Std_VersionInfoType* versioninfo);
```

---

## Module Selection by Use Case

### Basic ECU (Minimal)
- **System:** EcuM, Os, Det
- **Driver:** Can (or other bus)
- **Interface:** CanIf
- **Communication:** Com, PduR

### Standard ECU
- **System:** EcuM, Os, Det
- **Driver:** Can, Adc, Pwm, Dio
- **Communication:** CanIf, CanTp, Com, PduR
- **Diagnostic:** Dcm, Dem
- **Memory:** NvM, Fee, Fls

### Advanced ECU (Full Featured)
- **System:** EcuM, Os, StbM, SchM, Det
- **Driver:** Can, Fr, Spi, Adc, Pwm, Dio, Gpt
- **Communication:** CanIf, CanTp, CanNm, CanSM, FrIf, FrTp, FrNm, FrSM, Com, PduR, ComM
- **Diagnostic:** Dcm, Dem, FiM, Dlt
- **Memory:** NvM, Fee, Fls, Ea, Eep
- **Safety:** WdgM, WdgIf, E2E, CRC
- **Calibration:** Xcp, Cal

### Gateway ECU
- **System:** EcuM, Os, Det
- **Driver:** Can (multiple), Fr, Eth
- **Communication:** CanIf, FrIf, EthIf, PduR, IpduM, Com
- **Network:** ComM, CanSM, FrSM, EthSM, CanNm, FrNm, UdpNm

### Ethernet ECU
- **System:** EcuM, Os, StbM, Det
- **Driver:** Eth, EthTrcv
- **Communication:** EthIf, EthSM, SoAd, TcpIp, DoIP, SD
- **Application:** lwIP, SecOC

---

## Quick Reference: Enable Modules

Edit `boards/<your_board>/build_config.mk`:

```makefile
# Enable modules
MOD_USE += <MODULE_NAME>

# Set configuration flag
CFG_<MODULE_NAME> = y
```

Example:
```makefile
MOD_USE += CAN CANIF CANTP COM PDUR DCM DEM NVM
CFG_CAN = y
CFG_CANIF = y
CFG_CANTP = y
# ... etc
```

---

## Module Documentation Locations

- **Module Header**: `include/<Module>.h` - Public API
- **Module Config**: `boards/generic/config/<Module>_Cfg.h` - Configuration template
- **Module Source**: `<stack>/<Module>/<Module>.c` - Implementation
- **Module Makefile**: `<stack>/<Module>/<Module>.mod.mk` - Build rules

---

## Further Reading

- AUTOSAR Specification: https://www.autosar.org/standards/
- Development Guide: [AUTOSAR_DEVELOPMENT_GUIDE.md](AUTOSAR_DEVELOPMENT_GUIDE.md)
- Integration Examples: `boards/generic/config/`
