#!/bin/bash
################################################################################
# AUTOSAR Project Creation Script
#
# This script helps you quickly create a new AUTOSAR ECU project with
# proper structure for Software Components, BSW configuration, and RTE.
#
# Usage: ./create_autosar_project.sh <project_name> <board_template>
################################################################################

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CLASSIC_PLATFORM="$SCRIPT_DIR/classic-platform"

# Functions
print_header() {
    echo -e "${BLUE}================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}================================${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

# Check arguments
if [ "$#" -lt 1 ]; then
    echo "Usage: $0 <project_name> [board_template]"
    echo ""
    echo "Example:"
    echo "  $0 my_ecu_project"
    echo "  $0 engine_control mpc5516it"
    echo ""
    echo "Available board templates:"
    ls "$CLASSIC_PLATFORM/boards/" | grep -v "\.mk" | head -10
    echo "  ... and more"
    exit 1
fi

PROJECT_NAME="$1"
BOARD_TEMPLATE="${2:-generic}"

print_header "Creating AUTOSAR Project: $PROJECT_NAME"

# Validate inputs
if [ ! -d "$CLASSIC_PLATFORM" ]; then
    print_error "Classic platform not found at: $CLASSIC_PLATFORM"
    exit 1
fi

if [ ! -d "$CLASSIC_PLATFORM/boards/$BOARD_TEMPLATE" ]; then
    print_error "Board template not found: $BOARD_TEMPLATE"
    echo "Available boards:"
    ls "$CLASSIC_PLATFORM/boards/" | grep -v "\.mk"
    exit 1
fi

PROJECT_DIR="$CLASSIC_PLATFORM/boards/$PROJECT_NAME"

if [ -d "$PROJECT_DIR" ]; then
    print_error "Project already exists: $PROJECT_DIR"
    exit 1
fi

# Step 1: Create project structure
print_info "Creating project structure from template: $BOARD_TEMPLATE"
cp -r "$CLASSIC_PLATFORM/boards/$BOARD_TEMPLATE" "$PROJECT_DIR"
print_success "Project structure created"

# Step 2: Update build configuration
print_info "Configuring build system"
BUILD_CONFIG="$PROJECT_DIR/build_config.mk"

if [ -f "$BUILD_CONFIG" ]; then
    # Update board name
    sed -i.bak "s/BOARDNAME.*=.*/BOARDNAME = $PROJECT_NAME/" "$BUILD_CONFIG"
    rm -f "$BUILD_CONFIG.bak"
    print_success "Build configuration updated"
else
    print_info "Creating new build_config.mk"
    cat > "$BUILD_CONFIG" << EOF
# AUTOSAR Project: $PROJECT_NAME
# Generated: $(date)

# Board name
BOARDNAME = $PROJECT_NAME

# MCU Configuration (modify as needed)
CFG_MCU = MPC5516
ARCH = ppc

# Compiler (modify for your toolchain)
# CROSS_COMPILE = powerpc-eabi/bin/powerpc-eabi-

# Enabled BSW Modules
MOD_USE += CAN CANIF CANTP COM PDUR
MOD_USE += DCM DEM DET
MOD_USE += NVM FEE FLS
MOD_USE += ECUM OS

# Module Configuration Flags
CFG_CAN = y
CFG_CANIF = y
CFG_CANTP = y
CFG_COM = y
CFG_PDUR = y
CFG_DCM = y
CFG_DEM = y
CFG_DET = y
CFG_NVM = y
CFG_FEE = y
CFG_FLS = y
CFG_ECUM = y
CFG_OS = y

# Debug options
SELECT_CONSOLE = RAMLOG
EOF
    print_success "Build configuration created"
fi

# Step 3: Create SWC directory
print_info "Creating Software Component directory"
SWC_DIR="$PROJECT_DIR/swc"
mkdir -p "$SWC_DIR"

# Create example SWC
cat > "$SWC_DIR/${PROJECT_NAME}_Swc.c" << 'EOF'
/**
 * Software Component Implementation
 *
 * This is a template for your application software component.
 * Modify this file to implement your ECU application logic.
 */

#include "Rte_Type.h"
/* Add your RTE includes here */
/* #include "Rte_<YourSwc>.h" */

/* Global variables */
static boolean isInitialized = FALSE;

/**
 * Initialization Runnable
 * Called once during ECU startup
 */
void Swc_Init(void) {
    /* Initialize your component */
    isInitialized = TRUE;
}

/**
 * Periodic Runnable (10ms example)
 * Called every 10ms by the RTE
 */
void Swc_10ms_Runnable(void) {
    if (!isInitialized) {
        return;
    }

    /* Add your periodic logic here */
    /* Example: Read sensors, process data, control actuators */
}

/**
 * Event-triggered Runnable (example)
 * Called when a specific event occurs
 */
void Swc_OnEvent_Runnable(void) {
    /* Handle event */
}
EOF

cat > "$SWC_DIR/${PROJECT_NAME}_Swc.h" << 'EOF'
/**
 * Software Component Header
 */

#ifndef SWC_H_
#define SWC_H_

#include "Std_Types.h"

/* Function prototypes */
void Swc_Init(void);
void Swc_10ms_Runnable(void);
void Swc_OnEvent_Runnable(void);

#endif /* SWC_H_ */
EOF

print_success "Software Component template created"

# Step 4: Create main application
print_info "Creating main application file"
cat > "$PROJECT_DIR/main.c" << 'EOF'
/**
 * Main Application Entry Point
 */

#include "Rte_Main.h"
#include "EcuM.h"
#include "Os.h"

/* Include your SWC header */
/* #include "swc/<ProjectName>_Swc.h" */

/**
 * Main function
 * Entry point of the application
 */
void main(void) {
    /* ECU Manager handles hardware initialization */
    EcuM_Init();

    /* Start Runtime Environment */
    Rte_Start();

    /* Start Operating System */
    StartOS(OSDEFAULTAPPMODE);

    /* Should never reach here */
    while(1) {
        /* Error: OS failed to start */
    }
}

/**
 * OS Task: 10ms periodic task
 */
TASK(Task_10ms) {
    /* Call SWC runnables */
    /* Swc_10ms_Runnable(); */

    /* Call BSW main functions */
    /* Com_MainFunctionTx(); */
    /* Com_MainFunctionRx(); */

    TerminateTask();
}

/**
 * OS Task: Background task
 */
TASK(Task_Background) {
    /* Background processing */

    TerminateTask();
}
EOF

print_success "Main application created"

# Step 5: Create README for the project
print_info "Creating project README"
cat > "$PROJECT_DIR/README.md" << EOF
# AUTOSAR Project: $PROJECT_NAME

Generated: $(date)
Template: $BOARD_TEMPLATE

## Project Structure

\`\`\`
$PROJECT_NAME/
├── config/              # BSW module configurations
│   ├── Can_Cfg.h/c     # CAN driver configuration
│   ├── Com_Cfg.h/c     # COM module configuration
│   ├── EcuM_Cfg.h/c    # ECU Manager configuration
│   └── ...
├── swc/                 # Software Components
│   ├── ${PROJECT_NAME}_Swc.c
│   └── ${PROJECT_NAME}_Swc.h
├── main.c               # Main application
├── build_config.mk      # Build configuration
└── README.md            # This file
\`\`\`

## Build Instructions

### Prerequisites
- AUTOSAR classic-platform project
- Cross-compiler for target architecture
- Make

### Build Command

\`\`\`bash
cd classic-platform

# Build project
make BOARDDIR=$PROJECT_NAME \\
     CROSS_COMPILE=powerpc-eabi/bin/powerpc-eabi- \\
     BDIR=$PROJECT_NAME \\
     all

# Output: $PROJECT_NAME/obj_${PROJECT_NAME}/${PROJECT_NAME}.elf
\`\`\`

### Simulate (GNU/Linux)

If you want to test on host OS:

\`\`\`bash
# Change architecture in build_config.mk
# ARCH = gnulinux

make BOARDDIR=$PROJECT_NAME \\
     BDIR=$PROJECT_NAME \\
     all

./$PROJECT_NAME/obj_${PROJECT_NAME}/${PROJECT_NAME}
\`\`\`

## Configuration

### Enabled BSW Modules

Edit \`build_config.mk\` to enable/disable modules:

- Communication: CAN, CANIF, CANTP, COM, PDUR
- Diagnostic: DCM, DEM, DET
- Memory: NVM, FEE, FLS
- System: ECUM, OS

### Hardware Configuration

1. Edit \`config/*_Cfg.h\` files for module parameters
2. Edit \`config/*_Cfg.c\` files for configuration data
3. Adjust memory layout if needed

## Development Workflow

1. **Configure BSW**: Edit module configs in \`config/\`
2. **Implement SWCs**: Add logic in \`swc/\` directory
3. **Integrate in main.c**: Call SWC runnables in OS tasks
4. **Build**: Use make command above
5. **Test**: Simulate or flash to hardware
6. **Debug**: Use T32/GDB debugger

## Next Steps

- [ ] Configure hardware (CAN, SPI, ADC, etc.)
- [ ] Implement application logic in SWCs
- [ ] Configure communication (COM signals, PDUs)
- [ ] Set up diagnostic services (DCM, DEM)
- [ ] Test in simulator
- [ ] Flash to target hardware

## Documentation

- Complete development guide: ../../AUTOSAR_DEVELOPMENT_GUIDE.md
- Simulation guide: ../../SIMULATION_GUIDE.md
- Dashboard: http://localhost:8080

## Support

For questions and issues, refer to the AUTOSAR classic-platform documentation.
EOF

print_success "Project README created"

# Step 6: Summary
print_header "Project Created Successfully!"

echo ""
echo "Project Location: $PROJECT_DIR"
echo ""
echo -e "${GREEN}Next Steps:${NC}"
echo "1. Configure your hardware in: $PROJECT_DIR/config/"
echo "2. Implement application logic in: $PROJECT_DIR/swc/"
echo "3. Build the project:"
echo ""
echo -e "   ${YELLOW}cd $CLASSIC_PLATFORM${NC}"
echo -e "   ${YELLOW}make BOARDDIR=$PROJECT_NAME CROSS_COMPILE=<your-compiler> BDIR=$PROJECT_NAME all${NC}"
echo ""
echo "4. Read project-specific README: $PROJECT_DIR/README.md"
echo ""
echo -e "${BLUE}Documentation:${NC}"
echo "- Development Guide: $SCRIPT_DIR/AUTOSAR_DEVELOPMENT_GUIDE.md"
echo "- Dashboard: http://localhost:8080"
echo ""

print_success "Ready to start development!"
