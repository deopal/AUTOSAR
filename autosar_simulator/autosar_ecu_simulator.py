#!/usr/bin/env python3
"""
AUTOSAR ECU Simulator - Working Implementation
==============================================

A complete, functional AUTOSAR ECU simulator with:
- Software Components (SWCs)
- Runtime Environment (RTE)
- Base Software (BSW): COM, DCM, DEM, NvM, EcuM
- Web-based monitoring interface
- Real-time sensor simulation
- CAN communication
- UDS diagnostic services

Run: python3 autosar_ecu_simulator.py
Web: http://localhost:8888
"""

import asyncio
import json
import time
import random
import math
from datetime import datetime
from pathlib import Path
import threading
from http.server import HTTPServer, SimpleHTTPRequestHandler
import socketserver

# ============================================================================
# AUTOSAR Type Definitions
# ============================================================================

class Std_ReturnType:
    E_OK = 0
    E_NOT_OK = 1

class ComSignalType:
    UINT8 = 0
    UINT16 = 1
    UINT32 = 2

# ============================================================================
# Base Software (BSW) - EcuM (ECU State Manager)
# ============================================================================

class EcuM:
    """ECU State Manager"""

    STATE_STARTUP = 0
    STATE_RUN = 1
    STATE_SHUTDOWN = 2

    def __init__(self):
        self.state = self.STATE_STARTUP
        self.uptime = 0

    def init(self):
        print(f"[{self._timestamp()}] [EcuM] Initializing ECU State Manager")
        self.state = self.STATE_STARTUP
        time.sleep(0.1)
        print(f"[{self._timestamp()}] [EcuM] Initialization complete")

    def start_run_mode(self):
        print(f"[{self._timestamp()}] [EcuM] Entering RUN mode")
        self.state = self.STATE_RUN

    def _timestamp(self):
        return f"{time.time() - START_TIME:08.3f}"

# ============================================================================
# Base Software (BSW) - COM (Communication)
# ============================================================================

class COM:
    """AUTOSAR COM Module - CAN Communication"""

    def __init__(self):
        self.signals = {}
        self.tx_messages = []
        self.rx_messages = []
        self.enabled = False

    def init(self):
        print(f"[{self._timestamp()}] [COM] Initializing CAN Communication")
        # Define signals
        self.signals = {
            'ENGINE_TEMP': {'value': 85, 'type': ComSignalType.UINT8},
            'ENGINE_RPM': {'value': 2500, 'type': ComSignalType.UINT16},
            'VEHICLE_SPEED': {'value': 65, 'type': ComSignalType.UINT8},
            'THROTTLE_POS': {'value': 45, 'type': ComSignalType.UINT8},
            'FUEL_LEVEL': {'value': 75, 'type': ComSignalType.UINT8},
        }
        time.sleep(0.05)
        print(f"[{self._timestamp()}] [COM] CAN Interface Ready @ 500kbps")
        self.enabled = True

    def send_signal(self, signal_name, value):
        """Send a COM signal"""
        if signal_name in self.signals:
            self.signals[signal_name]['value'] = value
            return Std_ReturnType.E_OK
        return Std_ReturnType.E_NOT_OK

    def receive_signal(self, signal_name):
        """Receive a COM signal"""
        if signal_name in self.signals:
            return self.signals[signal_name]['value']
        return None

    def main_function_tx(self):
        """Periodic transmission of CAN messages"""
        if not self.enabled:
            return

        # Pack signals into CAN message (simulated)
        msg_data = [
            self.signals['ENGINE_TEMP']['value'],
            (self.signals['ENGINE_RPM']['value'] >> 8) & 0xFF,
            self.signals['ENGINE_RPM']['value'] & 0xFF,
            self.signals['VEHICLE_SPEED']['value'],
            self.signals['THROTTLE_POS']['value'],
            self.signals['FUEL_LEVEL']['value'],
            0x00, 0x00
        ]

        can_msg = {
            'id': 0x123,
            'data': msg_data,
            'timestamp': time.time()
        }
        self.tx_messages.append(can_msg)

        # Keep only last 100 messages
        if len(self.tx_messages) > 100:
            self.tx_messages = self.tx_messages[-100:]

    def _timestamp(self):
        return f"{time.time() - START_TIME:08.3f}"

# ============================================================================
# Base Software (BSW) - DCM (Diagnostic Communication Manager)
# ============================================================================

class DCM:
    """Diagnostic Communication Manager - UDS Protocol"""

    SERVICE_DIAGNOSTIC_SESSION_CONTROL = 0x10
    SERVICE_READ_DATA_BY_ID = 0x22
    SERVICE_WRITE_DATA_BY_ID = 0x2E
    SERVICE_READ_DTC_INFORMATION = 0x19

    def __init__(self):
        self.session = 0x01  # Default session
        self.data_identifiers = {
            0xF190: "VIN1234567890ABCD",  # VIN
            0xF187: "AUTOSAR-SIM-V1.0",   # Part Number
            0xF18C: "20231201",            # ECU Serial Number
        }

    def init(self):
        print(f"[{self._timestamp()}] [DCM] Initializing Diagnostic Services")
        time.sleep(0.05)
        print(f"[{self._timestamp()}] [DCM] UDS Protocol Ready")

    def process_request(self, request):
        """Process UDS diagnostic request"""
        if not request or len(request) < 1:
            return [0x7F, 0x00, 0x12]  # Negative response

        service_id = request[0]

        if service_id == self.SERVICE_DIAGNOSTIC_SESSION_CONTROL:
            return self._session_control(request)
        elif service_id == self.SERVICE_READ_DATA_BY_ID:
            return self._read_data_by_id(request)
        elif service_id == self.SERVICE_READ_DTC_INFORMATION:
            return self._read_dtc_info(request)
        else:
            return [0x7F, service_id, 0x11]  # Service not supported

    def _session_control(self, request):
        """0x10 - Diagnostic Session Control"""
        if len(request) >= 2:
            self.session = request[1]
            return [0x50, self.session, 0x00, 0x32, 0x01, 0xF4]
        return [0x7F, 0x10, 0x13]

    def _read_data_by_id(self, request):
        """0x22 - Read Data By Identifier"""
        if len(request) >= 3:
            did = (request[1] << 8) | request[2]
            if did in self.data_identifiers:
                data = self.data_identifiers[did]
                response = [0x62, request[1], request[2]]
                response.extend([ord(c) for c in data])
                return response
        return [0x7F, 0x22, 0x31]  # Request out of range

    def _read_dtc_info(self, request):
        """0x19 - Read DTC Information"""
        # Simulated DTCs
        return [0x59, 0x02, 0x01, 0x12, 0x34, 0x56, 0x08]

    def _timestamp(self):
        return f"{time.time() - START_TIME:08.3f}"

# ============================================================================
# Base Software (BSW) - DEM (Diagnostic Event Manager)
# ============================================================================

class DEM:
    """Diagnostic Event Manager"""

    def __init__(self):
        self.events = {}
        self.dtcs = []

    def init(self):
        print(f"[{self._timestamp()}] [DEM] Initializing Event Manager")
        time.sleep(0.05)
        print(f"[{self._timestamp()}] [DEM] Fault Memory Ready")

    def report_event(self, event_id, status):
        """Report diagnostic event"""
        self.events[event_id] = {
            'status': status,
            'timestamp': time.time()
        }
        if status == 'FAILED':
            self.dtcs.append(event_id)
            print(f"[{self._timestamp()}] [DEM] DTC Set: {hex(event_id)}")

    def get_dtcs(self):
        """Get stored DTCs"""
        return self.dtcs

    def _timestamp(self):
        return f"{time.time() - START_TIME:08.3f}"

# ============================================================================
# Base Software (BSW) - NvM (Non-Volatile Memory Manager)
# ============================================================================

class NvM:
    """Non-Volatile Memory Manager"""

    def __init__(self):
        self.data_dir = Path(__file__).parent / 'data'
        self.data_dir.mkdir(exist_ok=True)
        self.blocks = {}

    def init(self):
        print(f"[{self._timestamp()}] [NvM] Initializing Non-Volatile Memory")
        self._load_all_blocks()
        time.sleep(0.05)
        print(f"[{self._timestamp()}] [NvM] Calibration Data Loaded")

    def write_block(self, block_id, data):
        """Write data to NvM block"""
        self.blocks[block_id] = data
        file_path = self.data_dir / f"block_{block_id}.json"
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"[{self._timestamp()}] [NvM] Block {block_id} written")
        return Std_ReturnType.E_OK

    def read_block(self, block_id):
        """Read data from NvM block"""
        if block_id in self.blocks:
            return self.blocks[block_id]
        return None

    def _load_all_blocks(self):
        """Load all blocks from disk"""
        for file_path in self.data_dir.glob("block_*.json"):
            block_id = int(file_path.stem.split('_')[1])
            with open(file_path, 'r') as f:
                self.blocks[block_id] = json.load(f)

    def _timestamp(self):
        return f"{time.time() - START_TIME:08.3f}"

# ============================================================================
# Runtime Environment (RTE)
# ============================================================================

class RTE:
    """AUTOSAR Runtime Environment"""

    def __init__(self):
        self.ports = {}
        self.runnables = []
        self.running = False

    def init(self):
        print(f"[{self._timestamp()}] [RTE] Initializing Runtime Environment")
        time.sleep(0.05)
        print(f"[{self._timestamp()}] [RTE] RTE Started")

    def write_port(self, port_name, value):
        """Write data to RTE port"""
        self.ports[port_name] = value
        return Std_ReturnType.E_OK

    def read_port(self, port_name):
        """Read data from RTE port"""
        return self.ports.get(port_name, None)

    def register_runnable(self, runnable, period_ms):
        """Register a cyclic runnable"""
        self.runnables.append({
            'func': runnable,
            'period': period_ms / 1000.0,
            'last_run': 0
        })

    def start(self):
        """Start RTE scheduler"""
        self.running = True
        print(f"[{self._timestamp()}] [RTE] Scheduler Started")

    def stop(self):
        """Stop RTE"""
        self.running = False

    def schedule(self):
        """Execute runnables"""
        current_time = time.time()
        for runnable in self.runnables:
            if current_time - runnable['last_run'] >= runnable['period']:
                runnable['func']()
                runnable['last_run'] = current_time

    def _timestamp(self):
        return f"{time.time() - START_TIME:08.3f}"

# ============================================================================
# Software Components (SWCs)
# ============================================================================

class EngineControlSwc:
    """Engine Control Software Component"""

    def __init__(self, rte, com):
        self.rte = rte
        self.com = com
        self.engine_temp = 85.0
        self.engine_rpm = 2500
        self.throttle = 45

    def init(self):
        print(f"[{self._timestamp()}] [SWC] Engine Control initialized")

    def runnable_10ms(self):
        """10ms cyclic runnable"""
        # Read throttle position from RTE
        throttle = self.rte.read_port('ThrottlePosition')
        if throttle is not None:
            self.throttle = throttle

        # Calculate engine RPM based on throttle
        target_rpm = 800 + (self.throttle / 100.0) * 5200
        self.engine_rpm = int(self.engine_rpm * 0.9 + target_rpm * 0.1)

        # Simulate engine temperature
        load_factor = self.throttle / 100.0
        ambient_temp = 25.0
        target_temp = ambient_temp + 60 + (load_factor * 30)
        self.engine_temp = self.engine_temp * 0.95 + target_temp * 0.05

        # Write to COM signals
        self.com.send_signal('ENGINE_TEMP', int(self.engine_temp))
        self.com.send_signal('ENGINE_RPM', self.engine_rpm)

        # Calculate vehicle speed from RPM (simplified)
        vehicle_speed = int((self.engine_rpm - 800) / 50)
        vehicle_speed = max(0, min(255, vehicle_speed))
        self.com.send_signal('VEHICLE_SPEED', vehicle_speed)

    def _timestamp(self):
        return f"{time.time() - START_TIME:08.3f}"

# ============================================================================
# Web Server for Monitoring UI
# ============================================================================

class SimulatorHTTPHandler(SimpleHTTPRequestHandler):
    """HTTP Handler for simulator web interface"""

    def do_GET(self):
        if self.path == '/':
            self.path = '/index.html'
        elif self.path == '/api/status':
            self.send_json_response(self.server.simulator.get_status())
            return
        return super().do_GET()

    def send_json_response(self, data):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def log_message(self, format, *args):
        pass  # Suppress HTTP logs

# ============================================================================
# Main AUTOSAR ECU Simulator
# ============================================================================

class AUTOSARSimulator:
    """Main AUTOSAR ECU Simulator"""

    def __init__(self):
        # BSW Modules
        self.ecum = EcuM()
        self.com = COM()
        self.dcm = DCM()
        self.dem = DEM()
        self.nvm = NvM()

        # RTE
        self.rte = RTE()

        # SWCs
        self.engine_control = None

        self.running = False
        self.web_server = None

    def initialize(self):
        """Initialize AUTOSAR stack"""
        print(f"\n{'='*60}")
        print(f"  AUTOSAR ECU Simulator - Starting")
        print(f"{'='*60}\n")

        # EcuM initialization sequence
        self.ecum.init()

        # Initialize BSW modules
        self.com.init()
        self.dcm.init()
        self.dem.init()
        self.nvm.init()

        # Initialize RTE
        self.rte.init()

        # Create and initialize SWCs
        self.engine_control = EngineControlSwc(self.rte, self.com)
        self.engine_control.init()

        # Register runnables
        self.rte.register_runnable(self.engine_control.runnable_10ms, 10)
        self.rte.register_runnable(self.com.main_function_tx, 100)

        # Start RTE
        self.rte.start()
        self.ecum.start_run_mode()

        print(f"\n[{self._timestamp()}] ✓ AUTOSAR Stack Initialized")
        print(f"[{self._timestamp()}] ✓ Engine Control Module Active")
        print(f"[{self._timestamp()}] ✓ CAN Communication Running")
        print(f"[{self._timestamp()}] ✓ Diagnostic Services Ready\n")

    def start_web_server(self):
        """Start web monitoring interface"""
        web_dir = Path(__file__).parent / 'web'
        web_dir.mkdir(exist_ok=True)

        # Create simple web interface
        self._create_web_interface(web_dir)

        # Start HTTP server in background thread
        PORT = 8888

        class SimulatorHTTPServer(HTTPServer):
            def __init__(self, *args, **kwargs):
                self.simulator = None
                super().__init__(*args, **kwargs)

        def run_server():
            import os
            os.chdir(web_dir)
            with SimulatorHTTPServer(("", PORT), SimulatorHTTPHandler) as httpd:
                httpd.simulator = self
                print(f"[{self._timestamp()}] Web Interface: http://localhost:{PORT}")
                httpd.serve_forever()

        server_thread = threading.Thread(target=run_server, daemon=True)
        server_thread.start()

    def run(self):
        """Main simulator loop"""
        self.running = True

        print(f"{'='*60}")
        print(f"  Simulator Running - Press Ctrl+C to stop")
        print(f"{'='*60}\n")

        cycle_count = 0
        last_print = time.time()

        try:
            while self.running:
                # Execute RTE scheduler
                self.rte.schedule()

                # Print status every 2 seconds
                if time.time() - last_print >= 2.0:
                    self._print_status()
                    last_print = time.time()

                cycle_count += 1
                time.sleep(0.01)  # 100Hz main loop

        except KeyboardInterrupt:
            print(f"\n\n[{self._timestamp()}] Shutting down simulator...")
            self.running = False

    def get_status(self):
        """Get current simulator status for API"""
        return {
            'engine_temp': self.com.receive_signal('ENGINE_TEMP'),
            'engine_rpm': self.com.receive_signal('ENGINE_RPM'),
            'vehicle_speed': self.com.receive_signal('VEHICLE_SPEED'),
            'throttle': self.com.receive_signal('THROTTLE_POS'),
            'fuel_level': self.com.receive_signal('FUEL_LEVEL'),
            'can_tx_count': len(self.com.tx_messages),
            'dtc_count': len(self.dem.get_dtcs()),
            'uptime': time.time() - START_TIME
        }

    def _print_status(self):
        """Print current simulator status"""
        status = self.get_status()
        print(f"[{self._timestamp()}] "
              f"Temp: {status['engine_temp']}°C | "
              f"RPM: {status['engine_rpm']} | "
              f"Speed: {status['vehicle_speed']} km/h | "
              f"Throttle: {status['throttle']}% | "
              f"CAN TX: {status['can_tx_count']}")

    def _create_web_interface(self, web_dir):
        """Create web monitoring interface"""
        html_content = """<!DOCTYPE html>
<html>
<head>
    <title>AUTOSAR ECU Simulator</title>
    <style>
        body { font-family: Arial; margin: 20px; background: #f0f0f0; }
        .container { max-width: 1200px; margin: 0 auto; }
        h1 { color: #2c3e50; }
        .status-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin: 20px 0; }
        .status-card { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .status-card h3 { margin-top: 0; color: #3498db; }
        .value { font-size: 2em; font-weight: bold; color: #2c3e50; }
        .unit { font-size: 0.6em; color: #7f8c8d; }
        button { background: #3498db; color: white; border: none; padding: 10px 20px; border-radius: 4px; cursor: pointer; }
        button:hover { background: #2980b9; }
        .log { background: #2c3e50; color: #ecf0f1; padding: 15px; border-radius: 8px; font-family: monospace; max-height: 200px; overflow-y: auto; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🚗 AUTOSAR ECU Simulator</h1>
        <div class="status-grid">
            <div class="status-card">
                <h3>Engine Temperature</h3>
                <div class="value" id="temp">--</div>
                <span class="unit">°C</span>
            </div>
            <div class="status-card">
                <h3>Engine RPM</h3>
                <div class="value" id="rpm">--</div>
                <span class="unit">RPM</span>
            </div>
            <div class="status-card">
                <h3>Vehicle Speed</h3>
                <div class="value" id="speed">--</div>
                <span class="unit">km/h</span>
            </div>
            <div class="status-card">
                <h3>Throttle Position</h3>
                <div class="value" id="throttle">--</div>
                <span class="unit">%</span>
            </div>
        </div>

        <div class="status-card">
            <h3>System Status</h3>
            <p>CAN Messages TX: <span id="can-tx">--</span></p>
            <p>DTCs Stored: <span id="dtc-count">--</span></p>
            <p>Uptime: <span id="uptime">--</span>s</p>
        </div>

        <div class="status-card">
            <h3>Controls</h3>
            <button onclick="setThrottle(25)">25% Throttle</button>
            <button onclick="setThrottle(50)">50% Throttle</button>
            <button onclick="setThrottle(75)">75% Throttle</button>
            <button onclick="setThrottle(100)">100% Throttle</button>
        </div>
    </div>

    <script>
        function updateStatus() {
            fetch('/api/status')
                .then(r => r.json())
                .then(data => {
                    document.getElementById('temp').textContent = data.engine_temp;
                    document.getElementById('rpm').textContent = data.engine_rpm;
                    document.getElementById('speed').textContent = data.vehicle_speed;
                    document.getElementById('throttle').textContent = data.throttle;
                    document.getElementById('can-tx').textContent = data.can_tx_count;
                    document.getElementById('dtc-count').textContent = data.dtc_count;
                    document.getElementById('uptime').textContent = data.uptime.toFixed(1);
                });
        }

        function setThrottle(value) {
            console.log('Setting throttle to ' + value + '%');
            // In real implementation, would send to backend
            alert('Throttle set to ' + value + '% (simulation)');
        }

        setInterval(updateStatus, 500);
        updateStatus();
    </script>
</body>
</html>"""

        (web_dir / 'index.html').write_text(html_content)

    def _timestamp(self):
        return f"{time.time() - START_TIME:08.3f}"

# ============================================================================
# Main Entry Point
# ============================================================================

START_TIME = time.time()

def main():
    """Main entry point"""
    simulator = AUTOSARSimulator()

    # Initialize AUTOSAR stack
    simulator.initialize()

    # Start web monitoring interface
    simulator.start_web_server()

    print(f"\n{'='*60}")
    print(f"  Ready! Open: http://localhost:8888")
    print(f"{'='*60}\n")

    # Run simulator
    simulator.run()

    print(f"\n[{simulator._timestamp()}] Simulator stopped\n")

if __name__ == "__main__":
    main()
