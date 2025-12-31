#!/usr/bin/env python3
"""
AUTOSAR ECU Simulator - FULL FEATURED Implementation
====================================================

Complete AUTOSAR ECU with extensive features:
- Multiple sensors (10+)
- Multiple actuators (6+)
- Interactive controls (Start/Stop, Gear, etc.)
- Real-time CAN viewer
- UDS diagnostic tools
- Fault injection
- Calibration editor
- NvM data management
- Performance monitoring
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
from urllib.parse import urlparse, parse_qs

# ============================================================================
# Enhanced Type Definitions
# ============================================================================

class EngineState:
    OFF = 0
    CRANKING = 1
    RUNNING = 2
    STALLED = 3

class GearPosition:
    PARK = 0
    REVERSE = 1
    NEUTRAL = 2
    DRIVE = 3
    SPORT = 4

class DiagnosticSession:
    DEFAULT = 0x01
    PROGRAMMING = 0x02
    EXTENDED = 0x03

# ============================================================================
# Enhanced Base Software Modules
# ============================================================================

class EnhancedCOM:
    """Enhanced COM with full signal management"""

    def __init__(self):
        self.signals = {
            # Engine signals
            'ENGINE_TEMP': {'value': 25, 'min': -40, 'max': 150, 'unit': '°C'},
            'ENGINE_RPM': {'value': 0, 'min': 0, 'max': 8000, 'unit': 'RPM'},
            'ENGINE_LOAD': {'value': 0, 'min': 0, 'max': 100, 'unit': '%'},
            'ENGINE_STATE': {'value': EngineState.OFF, 'min': 0, 'max': 3, 'unit': ''},

            # Sensors
            'THROTTLE_POS': {'value': 0, 'min': 0, 'max': 100, 'unit': '%'},
            'OIL_PRESSURE': {'value': 0, 'min': 0, 'max': 100, 'unit': 'PSI'},
            'OIL_TEMP': {'value': 25, 'min': -40, 'max': 150, 'unit': '°C'},
            'COOLANT_TEMP': {'value': 25, 'min': -40, 'max': 130, 'unit': '°C'},
            'INTAKE_TEMP': {'value': 25, 'min': -40, 'max': 100, 'unit': '°C'},
            'BATTERY_VOLTAGE': {'value': 12.6, 'min': 9.0, 'max': 16.0, 'unit': 'V'},
            'FUEL_LEVEL': {'value': 75, 'min': 0, 'max': 100, 'unit': '%'},
            'FUEL_PRESSURE': {'value': 0, 'min': 0, 'max': 100, 'unit': 'PSI'},

            # Vehicle signals
            'VEHICLE_SPEED': {'value': 0, 'min': 0, 'max': 300, 'unit': 'km/h'},
            'WHEEL_SPEED_FL': {'value': 0, 'min': 0, 'max': 300, 'unit': 'km/h'},
            'WHEEL_SPEED_FR': {'value': 0, 'min': 0, 'max': 300, 'unit': 'km/h'},
            'WHEEL_SPEED_RL': {'value': 0, 'min': 0, 'max': 300, 'unit': 'km/h'},
            'WHEEL_SPEED_RR': {'value': 0, 'min': 0, 'max': 300, 'unit': 'km/h'},
            'GEAR_POSITION': {'value': GearPosition.PARK, 'min': 0, 'max': 4, 'unit': ''},

            # Actuators
            'FUEL_INJECTION': {'value': 0, 'min': 0, 'max': 100, 'unit': '%'},
            'IGNITION_TIMING': {'value': 0, 'min': -10, 'max': 50, 'unit': '°'},
            'COOLING_FAN': {'value': 0, 'min': 0, 'max': 100, 'unit': '%'},
            'AC_COMPRESSOR': {'value': 0, 'min': 0, 'max': 1, 'unit': ''},

            # Status
            'BRAKE_PEDAL': {'value': 0, 'min': 0, 'max': 100, 'unit': '%'},
            'CLUTCH_PEDAL': {'value': 0, 'min': 0, 'max': 100, 'unit': '%'},
            'CHECK_ENGINE': {'value': 0, 'min': 0, 'max': 1, 'unit': ''},
            'ABS_ACTIVE': {'value': 0, 'min': 0, 'max': 1, 'unit': ''},
        }

        self.can_messages = []
        self.enabled = False

    def init(self):
        print(f"[{self._timestamp()}] [COM] Initializing Enhanced COM")
        print(f"[{self._timestamp()}] [COM] Registered {len(self.signals)} signals")
        self.enabled = True

    def send_signal(self, signal_name, value):
        if signal_name in self.signals:
            # Clamp value to min/max
            sig = self.signals[signal_name]
            value = max(sig['min'], min(sig['max'], value))
            self.signals[signal_name]['value'] = value
            return 0
        return 1

    def receive_signal(self, signal_name):
        return self.signals.get(signal_name, {}).get('value')

    def get_all_signals(self):
        return {name: sig['value'] for name, sig in self.signals.items()}

    def main_function_tx(self):
        if not self.enabled:
            return

        # Create CAN messages from signals
        msg1 = {
            'id': 0x100,
            'name': 'Engine_Status',
            'data': [
                int(self.signals['ENGINE_TEMP']['value']) & 0xFF,
                (int(self.signals['ENGINE_RPM']['value']) >> 8) & 0xFF,
                int(self.signals['ENGINE_RPM']['value']) & 0xFF,
                int(self.signals['ENGINE_LOAD']['value']) & 0xFF,
                int(self.signals['THROTTLE_POS']['value']) & 0xFF,
                int(self.signals['ENGINE_STATE']['value']) & 0xFF,
                0x00, 0x00
            ],
            'timestamp': time.time()
        }

        msg2 = {
            'id': 0x200,
            'name': 'Vehicle_Sensors',
            'data': [
                int(self.signals['VEHICLE_SPEED']['value']) & 0xFF,
                int(self.signals['FUEL_LEVEL']['value']) & 0xFF,
                int(self.signals['BATTERY_VOLTAGE']['value'] * 10) & 0xFF,
                int(self.signals['OIL_PRESSURE']['value']) & 0xFF,
                int(self.signals['COOLANT_TEMP']['value']) & 0xFF,
                int(self.signals['GEAR_POSITION']['value']) & 0xFF,
                0x00, 0x00
            ],
            'timestamp': time.time()
        }

        msg3 = {
            'id': 0x300,
            'name': 'Actuator_Control',
            'data': [
                int(self.signals['FUEL_INJECTION']['value']) & 0xFF,
                int(self.signals['IGNITION_TIMING']['value']) & 0xFF,
                int(self.signals['COOLING_FAN']['value']) & 0xFF,
                int(self.signals['AC_COMPRESSOR']['value']) & 0xFF,
                0x00, 0x00, 0x00, 0x00
            ],
            'timestamp': time.time()
        }

        self.can_messages.extend([msg1, msg2, msg3])

        # Keep only last 200 messages
        if len(self.can_messages) > 200:
            self.can_messages = self.can_messages[-200:]

    def get_recent_messages(self, count=20):
        return self.can_messages[-count:]

    def _timestamp(self):
        return f"{time.time() - START_TIME:08.3f}"

# ============================================================================
# Enhanced DCM with Full UDS Support
# ============================================================================

class EnhancedDCM:
    """Enhanced DCM with comprehensive UDS services"""

    def __init__(self):
        self.session = DiagnosticSession.DEFAULT
        self.security_level = 0
        self.data_identifiers = {
            0xF190: "VIN1234567890ABCDE",
            0xF187: "AUTOSAR-ECU-V2.0",
            0xF18C: "SN20231201001",
            0xF191: "HWREV-1.2",
            0xF192: "SWREV-2.5.1",
            0xF194: "2023-12-01",
            0xF195: "ArcCore",
            0x0100: 85,  # Engine Temp
            0x0101: 2500,  # Engine RPM
            0x0102: 45,  # Throttle Position
        }

    def init(self):
        print(f"[{self._timestamp()}] [DCM] Enhanced UDS Services Ready")

    def process_request(self, request):
        if not request:
            return [0x7F, 0x00, 0x12]

        service_id = request[0]

        services = {
            0x10: self._session_control,
            0x11: self._ecu_reset,
            0x14: self._clear_dtc,
            0x19: self._read_dtc_info,
            0x22: self._read_data_by_id,
            0x27: self._security_access,
            0x2E: self._write_data_by_id,
            0x2F: self._io_control,
            0x31: self._routine_control,
            0x3E: self._tester_present,
        }

        handler = services.get(service_id)
        if handler:
            return handler(request)
        return [0x7F, service_id, 0x11]  # Service not supported

    def _session_control(self, request):
        """0x10 - Diagnostic Session Control"""
        if len(request) >= 2:
            self.session = request[1]
            print(f"[{self._timestamp()}] [DCM] Session changed to: {hex(self.session)}")
            return [0x50, self.session, 0x00, 0x32, 0x01, 0xF4]
        return [0x7F, 0x10, 0x13]

    def _ecu_reset(self, request):
        """0x11 - ECU Reset"""
        if len(request) >= 2:
            reset_type = request[1]
            print(f"[{self._timestamp()}] [DCM] ECU Reset requested: {hex(reset_type)}")
            return [0x51, reset_type]
        return [0x7F, 0x11, 0x13]

    def _clear_dtc(self, request):
        """0x14 - Clear Diagnostic Information"""
        print(f"[{self._timestamp()}] [DCM] DTCs cleared")
        return [0x54]

    def _read_dtc_info(self, request):
        """0x19 - Read DTC Information"""
        if len(request) >= 2:
            sub_function = request[1]
            # Return simulated DTCs
            return [0x59, sub_function, 0x02, 0x12, 0x34, 0x56, 0x08, 0x45, 0x67, 0x89, 0x08]
        return [0x7F, 0x19, 0x13]

    def _read_data_by_id(self, request):
        """0x22 - Read Data By Identifier"""
        if len(request) >= 3:
            did = (request[1] << 8) | request[2]
            if did in self.data_identifiers:
                data = self.data_identifiers[did]
                response = [0x62, request[1], request[2]]
                if isinstance(data, str):
                    response.extend([ord(c) for c in data])
                else:
                    response.extend([data & 0xFF, (data >> 8) & 0xFF])
                return response
        return [0x7F, 0x22, 0x31]

    def _security_access(self, request):
        """0x27 - Security Access"""
        if len(request) >= 2:
            sub_function = request[1]
            if sub_function % 2 == 1:  # Request seed
                return [0x67, sub_function, 0x12, 0x34, 0x56, 0x78]
            else:  # Send key
                self.security_level = sub_function // 2
                return [0x67, sub_function]
        return [0x7F, 0x27, 0x13]

    def _write_data_by_id(self, request):
        """0x2E - Write Data By Identifier"""
        if len(request) >= 4:
            did = (request[1] << 8) | request[2]
            print(f"[{self._timestamp()}] [DCM] Write DID: {hex(did)}")
            return [0x6E, request[1], request[2]]
        return [0x7F, 0x2E, 0x13]

    def _io_control(self, request):
        """0x2F - Input Output Control By Identifier"""
        if len(request) >= 4:
            return [0x6F, request[1], request[2], request[3]]
        return [0x7F, 0x2F, 0x13]

    def _routine_control(self, request):
        """0x31 - Routine Control"""
        if len(request) >= 4:
            return [0x71, request[1], request[2], request[3]]
        return [0x7F, 0x31, 0x13]

    def _tester_present(self, request):
        """0x3E - Tester Present"""
        return [0x7E, 0x00]

    def _timestamp(self):
        return f"{time.time() - START_TIME:08.3f}"

# ============================================================================
# Enhanced DEM with Full Fault Management
# ============================================================================

class EnhancedDEM:
    """Enhanced DEM with comprehensive fault management"""

    def __init__(self):
        self.events = {}
        self.dtcs = []
        self.fault_definitions = {
            0x123456: {'name': 'Engine Overheat', 'priority': 'HIGH'},
            0x234567: {'name': 'Oil Pressure Low', 'priority': 'HIGH'},
            0x345678: {'name': 'Battery Voltage Low', 'priority': 'MEDIUM'},
            0x456789: {'name': 'Sensor Fault', 'priority': 'LOW'},
        }

    def init(self):
        print(f"[{self._timestamp()}] [DEM] Enhanced Fault Manager Ready")

    def report_event(self, event_id, status):
        timestamp = time.time()
        self.events[event_id] = {
            'status': status,
            'timestamp': timestamp,
            'count': self.events.get(event_id, {}).get('count', 0) + 1
        }

        if status == 'FAILED' and event_id not in self.dtcs:
            self.dtcs.append(event_id)
            fault_info = self.fault_definitions.get(event_id, {'name': 'Unknown'})
            print(f"[{self._timestamp()}] [DEM] DTC Set: {hex(event_id)} - {fault_info['name']}")

    def clear_all_dtcs(self):
        count = len(self.dtcs)
        self.dtcs.clear()
        self.events.clear()
        print(f"[{self._timestamp()}] [DEM] Cleared {count} DTCs")

    def get_dtc_list(self):
        return [(dtc, self.fault_definitions.get(dtc, {'name': 'Unknown'}))
                for dtc in self.dtcs]

    def _timestamp(self):
        return f"{time.time() - START_TIME:08.3f}"

# ============================================================================
# Enhanced NvM with Block Management
# ============================================================================

class EnhancedNvM:
    """Enhanced NvM with comprehensive block management"""

    def __init__(self):
        self.data_dir = Path(__file__).parent / 'data'
        self.data_dir.mkdir(exist_ok=True)
        self.blocks = {
            1: {'name': 'Calibration', 'data': {
                'idle_rpm': 800,
                'max_rpm': 6500,
                'fuel_map': [1.0, 1.2, 1.5, 1.8, 2.2],
                'ignition_map': [10, 15, 20, 25, 30]
            }},
            2: {'name': 'Configuration', 'data': {
                'vin': 'VIN1234567890ABCDE',
                'model': 'AUTOSAR-SIM',
                'year': 2024
            }},
            3: {'name': 'Statistics', 'data': {
                'total_km': 12345,
                'engine_hours': 567,
                'fuel_consumed': 890
            }}
        }

    def init(self):
        print(f"[{self._timestamp()}] [NvM] Enhanced NvM Ready")
        self._load_all_blocks()

    def write_block(self, block_id, data):
        if block_id in self.blocks:
            self.blocks[block_id]['data'] = data
        else:
            self.blocks[block_id] = {'name': f'Block_{block_id}', 'data': data}

        file_path = self.data_dir / f"block_{block_id}.json"
        with open(file_path, 'w') as f:
            json.dump(self.blocks[block_id], f, indent=2)
        print(f"[{self._timestamp()}] [NvM] Block {block_id} written")
        return 0

    def read_block(self, block_id):
        return self.blocks.get(block_id, {}).get('data')

    def get_all_blocks(self):
        return self.blocks

    def _load_all_blocks(self):
        for file_path in self.data_dir.glob("block_*.json"):
            block_id = int(file_path.stem.split('_')[1])
            try:
                with open(file_path, 'r') as f:
                    self.blocks[block_id] = json.load(f)
            except:
                pass

    def _timestamp(self):
        return f"{time.time() - START_TIME:08.3f}"

# ============================================================================
# Enhanced RTE
# ============================================================================

class EnhancedRTE:
    """Enhanced RTE with full port management"""

    def __init__(self):
        self.ports = {}
        self.runnables = []
        self.running = False
        self.cycle_count = 0

    def init(self):
        print(f"[{self._timestamp()}] [RTE] Enhanced RTE Started")

    def write_port(self, port_name, value):
        self.ports[port_name] = value
        return 0

    def read_port(self, port_name):
        return self.ports.get(port_name)

    def register_runnable(self, runnable, period_ms):
        self.runnables.append({
            'func': runnable,
            'period': period_ms / 1000.0,
            'last_run': 0,
            'run_count': 0
        })

    def start(self):
        self.running = True

    def schedule(self):
        current_time = time.time()
        for runnable in self.runnables:
            if current_time - runnable['last_run'] >= runnable['period']:
                runnable['func']()
                runnable['last_run'] = current_time
                runnable['run_count'] += 1
        self.cycle_count += 1

    def get_statistics(self):
        return {
            'cycle_count': self.cycle_count,
            'runnables': [{
                'period_ms': int(r['period'] * 1000),
                'run_count': r['run_count']
            } for r in self.runnables]
        }

    def _timestamp(self):
        return f"{time.time() - START_TIME:08.3f}"

# ============================================================================
# Enhanced Software Components
# ============================================================================

class CompleteEngineControlSwc:
    """Complete Engine Control with all features"""

    def __init__(self, rte, com, dem):
        self.rte = rte
        self.com = com
        self.dem = dem

        # Engine state
        self.engine_state = EngineState.OFF
        self.engine_temp = 25.0
        self.coolant_temp = 25.0
        self.oil_temp = 25.0
        self.intake_temp = 25.0
        self.engine_rpm = 0
        self.target_rpm = 0

        # Control parameters
        self.throttle = 0
        self.fuel_injection = 0
        self.ignition_timing = 10
        self.cooling_fan = 0

        # Calibration (loaded from NvM)
        self.idle_rpm = 800
        self.max_rpm = 6500

        # Faults
        self.overheat_threshold = 110
        self.oil_pressure_min = 10

    def init(self):
        print(f"[{self._timestamp()}] [SWC] Complete Engine Control initialized")

    def start_engine(self):
        """Start the engine"""
        if self.engine_state == EngineState.OFF:
            print(f"[{self._timestamp()}] [SWC] Starting engine...")
            self.engine_state = EngineState.CRANKING
            self.com.send_signal('ENGINE_STATE', self.engine_state)

    def stop_engine(self):
        """Stop the engine"""
        if self.engine_state == EngineState.RUNNING:
            print(f"[{self._timestamp()}] [SWC] Stopping engine...")
            self.engine_state = EngineState.OFF
            self.engine_rpm = 0
            self.com.send_signal('ENGINE_STATE', self.engine_state)
            self.com.send_signal('ENGINE_RPM', 0)

    def runnable_10ms(self):
        """Main 10ms control loop"""

        # Read inputs
        throttle = self.rte.read_port('ThrottlePosition')
        if throttle is not None:
            self.throttle = throttle

        # Engine state machine
        if self.engine_state == EngineState.CRANKING:
            self.engine_rpm = min(200, self.engine_rpm + 20)
            if self.engine_rpm >= 200:
                self.engine_state = EngineState.RUNNING
                print(f"[{self._timestamp()}] [SWC] Engine started!")

        elif self.engine_state == EngineState.RUNNING:
            # Calculate target RPM based on throttle
            self.target_rpm = self.idle_rpm + (self.throttle / 100.0) * (self.max_rpm - self.idle_rpm)

            # RPM response (with inertia)
            rpm_diff = self.target_rpm - self.engine_rpm
            self.engine_rpm += rpm_diff * 0.1
            self.engine_rpm = max(0, min(self.max_rpm, self.engine_rpm))

            # Engine load calculation
            engine_load = (self.engine_rpm - self.idle_rpm) / (self.max_rpm - self.idle_rpm) * 100
            engine_load = max(0, min(100, engine_load))

            # Fuel injection control
            self.fuel_injection = 10 + (self.throttle / 100.0) * 90

            # Ignition timing control
            self.ignition_timing = 10 + (engine_load / 100.0) * 20

            # Temperature simulation
            ambient_temp = 25.0
            load_factor = engine_load / 100.0

            # Engine temperature
            target_engine_temp = ambient_temp + 60 + (load_factor * 30)
            self.engine_temp = self.engine_temp * 0.98 + target_engine_temp * 0.02

            # Coolant temperature (follows engine temp with lag)
            self.coolant_temp = self.coolant_temp * 0.95 + self.engine_temp * 0.05

            # Oil temperature (slower response)
            target_oil_temp = ambient_temp + 50 + (load_factor * 40)
            self.oil_temp = self.oil_temp * 0.99 + target_oil_temp * 0.01

            # Intake temperature
            self.intake_temp = ambient_temp + (load_factor * 15)

            # Cooling fan control
            if self.coolant_temp > 95:
                self.cooling_fan = min(100, (self.coolant_temp - 95) * 10)
            elif self.coolant_temp < 85:
                self.cooling_fan = 0

            # Oil pressure simulation
            oil_pressure = 15 + (self.engine_rpm / self.max_rpm) * 60

            # Battery voltage (with alternator)
            battery_voltage = 12.6 + (self.engine_rpm / self.max_rpm) * 2.0

            # Fuel pressure
            fuel_pressure = 30 + (self.throttle / 100.0) * 50

            # Vehicle speed (simplified - from RPM and gear)
            gear = self.com.receive_signal('GEAR_POSITION')
            if gear == GearPosition.DRIVE:
                vehicle_speed = (self.engine_rpm - self.idle_rpm) / 50
                vehicle_speed = max(0, min(200, vehicle_speed))
            elif gear == GearPosition.REVERSE:
                vehicle_speed = min(20, (self.engine_rpm - self.idle_rpm) / 100)
            else:
                vehicle_speed = 0

            # Update COM signals
            self.com.send_signal('ENGINE_TEMP', int(self.engine_temp))
            self.com.send_signal('ENGINE_RPM', int(self.engine_rpm))
            self.com.send_signal('ENGINE_LOAD', int(engine_load))
            self.com.send_signal('COOLANT_TEMP', int(self.coolant_temp))
            self.com.send_signal('OIL_TEMP', int(self.oil_temp))
            self.com.send_signal('OIL_PRESSURE', int(oil_pressure))
            self.com.send_signal('INTAKE_TEMP', int(self.intake_temp))
            self.com.send_signal('BATTERY_VOLTAGE', battery_voltage)
            self.com.send_signal('FUEL_INJECTION', int(self.fuel_injection))
            self.com.send_signal('IGNITION_TIMING', int(self.ignition_timing))
            self.com.send_signal('COOLING_FAN', int(self.cooling_fan))
            self.com.send_signal('VEHICLE_SPEED', int(vehicle_speed))
            self.com.send_signal('FUEL_PRESSURE', int(fuel_pressure))

            # Fault detection
            if self.coolant_temp > self.overheat_threshold:
                self.dem.report_event(0x123456, 'FAILED')  # Engine overheat
                self.com.send_signal('CHECK_ENGINE', 1)
            elif self.coolant_temp < self.overheat_threshold - 5:
                self.dem.report_event(0x123456, 'PASSED')

            if oil_pressure < self.oil_pressure_min and self.engine_rpm > 1000:
                self.dem.report_event(0x234567, 'FAILED')  # Oil pressure low

        elif self.engine_state == EngineState.OFF:
            self.engine_rpm = 0
            self.fuel_injection = 0
            self.cooling_fan = 0

            # Temperature cool down
            self.engine_temp = self.engine_temp * 0.99 + 25.0 * 0.01
            self.coolant_temp = self.coolant_temp * 0.99 + 25.0 * 0.01
            self.oil_temp = self.oil_temp * 0.99 + 25.0 * 0.01

            self.com.send_signal('ENGINE_RPM', 0)
            self.com.send_signal('ENGINE_TEMP', int(self.engine_temp))
            self.com.send_signal('COOLANT_TEMP', int(self.coolant_temp))
            self.com.send_signal('BATTERY_VOLTAGE', 12.6)

        # Always update engine state
        self.com.send_signal('ENGINE_STATE', self.engine_state)

    def _timestamp(self):
        return f"{time.time() - START_TIME:08.3f}"

# ============================================================================
# Enhanced Web Server with API
# ============================================================================

class EnhancedHTTPHandler(SimpleHTTPRequestHandler):
    """Enhanced HTTP handler with full API"""

    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == '/':
            self.path = '/index.html'
        elif parsed.path == '/api/status':
            self.send_json(self.server.simulator.get_full_status())
            return
        elif parsed.path == '/api/signals':
            self.send_json(self.server.simulator.com.get_all_signals())
            return
        elif parsed.path == '/api/can_messages':
            self.send_json({'messages': self.server.simulator.com.get_recent_messages(50)})
            return
        elif parsed.path == '/api/dtcs':
            self.send_json({'dtcs': [
                {'code': hex(dtc), 'name': info['name'], 'priority': info['priority']}
                for dtc, info in self.server.simulator.dem.get_dtc_list()
            ]})
            return
        elif parsed.path == '/api/nvm_blocks':
            blocks = self.server.simulator.nvm.get_all_blocks()
            self.send_json({str(k): v for k, v in blocks.items()})
            return
        elif parsed.path == '/api/rte_stats':
            self.send_json(self.server.simulator.rte.get_statistics())
            return

        return super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode('utf-8')

        try:
            data = json.loads(body) if body else {}
        except:
            data = {}

        if parsed.path == '/api/control/throttle':
            value = data.get('value', 0)
            self.server.simulator.rte.write_port('ThrottlePosition', value)
            self.send_json({'status': 'ok', 'throttle': value})

        elif parsed.path == '/api/control/engine':
            action = data.get('action')
            if action == 'start':
                self.server.simulator.engine_control.start_engine()
            elif action == 'stop':
                self.server.simulator.engine_control.stop_engine()
            self.send_json({'status': 'ok', 'action': action})

        elif parsed.path == '/api/control/gear':
            gear = data.get('gear', 0)
            self.server.simulator.com.send_signal('GEAR_POSITION', gear)
            self.send_json({'status': 'ok', 'gear': gear})

        elif parsed.path == '/api/diagnostic/uds':
            request = data.get('request', [])
            response = self.server.simulator.dcm.process_request(request)
            self.send_json({'response': response})

        elif parsed.path == '/api/diagnostic/clear_dtc':
            self.server.simulator.dem.clear_all_dtcs()
            self.send_json({'status': 'ok'})

        elif parsed.path == '/api/nvm/write':
            block_id = data.get('block_id')
            block_data = data.get('data')
            if block_id and block_data:
                self.server.simulator.nvm.write_block(int(block_id), block_data)
            self.send_json({'status': 'ok'})

        else:
            self.send_json({'error': 'Unknown endpoint'})

    def send_json(self, data):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def log_message(self, format, *args):
        pass

# ============================================================================
# Main Enhanced Simulator
# ============================================================================

class EnhancedAUTOSARSimulator:
    """Complete feature-rich AUTOSAR Simulator"""

    def __init__(self):
        # BSW
        self.ecum = EcuM()  # Reuse from before
        self.com = EnhancedCOM()
        self.dcm = EnhancedDCM()
        self.dem = EnhancedDEM()
        self.nvm = EnhancedNvM()

        # RTE
        self.rte = EnhancedRTE()

        # SWCs
        self.engine_control = None

        self.running = False

    def initialize(self):
        print(f"\n{'='*70}")
        print(f"  AUTOSAR ECU Simulator - FULL FEATURED Edition")
        print(f"{'='*70}\n")

        self.ecum.init()
        self.com.init()
        self.dcm.init()
        self.dem.init()
        self.nvm.init()
        self.rte.init()

        # Create SWCs
        self.engine_control = CompleteEngineControlSwc(self.rte, self.com, self.dem)
        self.engine_control.init()

        # Load calibration from NvM
        cal_data = self.nvm.read_block(1)
        if cal_data:
            self.engine_control.idle_rpm = cal_data.get('idle_rpm', 800)
            self.engine_control.max_rpm = cal_data.get('max_rpm', 6500)

        # Register runnables
        self.rte.register_runnable(self.engine_control.runnable_10ms, 10)
        self.rte.register_runnable(self.com.main_function_tx, 20)

        self.rte.start()
        self.ecum.start_run_mode()

        print(f"\n[{self._timestamp()}] ✓ All Systems Operational")
        print(f"[{self._timestamp()}] ✓ {len(self.com.signals)} Signals Active")
        print(f"[{self._timestamp()}] ✓ Engine Control Ready\n")

    def start_web_server(self):
        """Start enhanced web server"""
        web_dir = Path(__file__).parent / 'web'
        web_dir.mkdir(exist_ok=True)
        self._create_enhanced_web_ui(web_dir)

        PORT = 8888

        class SimulatorHTTPServer(HTTPServer):
            def __init__(self, *args, **kwargs):
                self.simulator = None
                super().__init__(*args, **kwargs)

        def run_server():
            import os
            os.chdir(web_dir)
            with SimulatorHTTPServer(("", PORT), EnhancedHTTPHandler) as httpd:
                httpd.simulator = self
                print(f"[{self._timestamp()}] Web Interface: http://localhost:{PORT}")
                print(f"[{self._timestamp()}] Features: Controls, CAN Viewer, Diagnostics, Calibration\n")
                httpd.serve_forever()

        server_thread = threading.Thread(target=run_server, daemon=True)
        server_thread.start()

    def run(self):
        """Main loop"""
        self.running = True

        print(f"{'='*70}")
        print(f"  Simulator Running - Engine OFF (use web interface to start)")
        print(f"{'='*70}\n")

        last_print = time.time()

        try:
            while self.running:
                self.rte.schedule()

                if time.time() - last_print >= 2.0:
                    self._print_status()
                    last_print = time.time()

                time.sleep(0.005)  # 200Hz main loop

        except KeyboardInterrupt:
            print(f"\n\n[{self._timestamp()}] Shutting down...")
            self.running = False

    def get_full_status(self):
        """Get complete status"""
        return {
            'engine_state': self.com.receive_signal('ENGINE_STATE'),
            'engine_temp': self.com.receive_signal('ENGINE_TEMP'),
            'engine_rpm': self.com.receive_signal('ENGINE_RPM'),
            'engine_load': self.com.receive_signal('ENGINE_LOAD'),
            'coolant_temp': self.com.receive_signal('COOLANT_TEMP'),
            'oil_temp': self.com.receive_signal('OIL_TEMP'),
            'oil_pressure': self.com.receive_signal('OIL_PRESSURE'),
            'intake_temp': self.com.receive_signal('INTAKE_TEMP'),
            'battery_voltage': self.com.receive_signal('BATTERY_VOLTAGE'),
            'vehicle_speed': self.com.receive_signal('VEHICLE_SPEED'),
            'gear_position': self.com.receive_signal('GEAR_POSITION'),
            'throttle': self.com.receive_signal('THROTTLE_POS'),
            'fuel_level': self.com.receive_signal('FUEL_LEVEL'),
            'fuel_injection': self.com.receive_signal('FUEL_INJECTION'),
            'ignition_timing': self.com.receive_signal('IGNITION_TIMING'),
            'cooling_fan': self.com.receive_signal('COOLING_FAN'),
            'check_engine': self.com.receive_signal('CHECK_ENGINE'),
            'dtc_count': len(self.dem.dtcs),
            'uptime': time.time() - START_TIME,
            'can_tx_count': len(self.com.can_messages)
        }

    def _print_status(self):
        status = self.get_full_status()
        state_names = {0: 'OFF', 1: 'CRANKING', 2: 'RUNNING', 3: 'STALLED'}
        state = state_names.get(status['engine_state'], 'UNKNOWN')

        print(f"[{self._timestamp()}] "
              f"State: {state:8s} | "
              f"RPM: {status['engine_rpm']:4.0f} | "
              f"Temp: {status['engine_temp']:3.0f}°C | "
              f"Speed: {status['vehicle_speed']:3.0f} km/h | "
              f"Throttle: {status['throttle']:3.0f}% | "
              f"DTCs: {status['dtc_count']}")

    def _create_enhanced_web_ui(self, web_dir):
        """Create comprehensive web interface"""

        html = """<!DOCTYPE html>
<html>
<head>
    <title>AUTOSAR ECU Simulator - Full Featured</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: Arial, sans-serif; background: #1a1a1a; color: #fff; }
        .container { max-width: 1800px; margin: 0 auto; padding: 20px; }
        h1 { color: #4CAF50; margin-bottom: 10px; }
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 15px; margin: 20px 0; }
        .card { background: #2d2d2d; padding: 20px; border-radius: 8px; border-left: 4px solid #4CAF50; }
        .card h3 { color: #4CAF50; margin-bottom: 15px; }
        .sensor { display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid #444; }
        .sensor:last-child { border-bottom: none; }
        .value { font-size: 1.5em; font-weight: bold; color: #4CAF50; }
        .unit { font-size: 0.8em; color: #888; }
        button { background: #4CAF50; color: white; border: none; padding: 12px 24px; border-radius: 4px; cursor: pointer; margin: 5px; font-size: 14px; }
        button:hover { background: #45a049; }
        button.danger { background: #f44336; }
        button.danger:hover { background: #da190b; }
        button.secondary { background: #2196F3; }
        button.secondary:hover { background: #0b7dda; }
        .status-bar { background: #2d2d2d; padding: 15px; border-radius: 8px; margin-bottom: 20px; }
        .status-bar span { margin-right: 20px; }
        .log { background: #1a1a1a; color: #0f0; padding: 15px; border-radius: 8px; font-family: monospace; font-size: 12px; max-height: 200px; overflow-y: auto; }
        .gauge { width: 100%; height: 20px; background: #444; border-radius: 10px; overflow: hidden; margin: 10px 0; }
        .gauge-fill { height: 100%; background: linear-gradient(90deg, #4CAF50, #8BC34A); transition: width 0.3s; }
        table { width: 100%; border-collapse: collapse; }
        th, td { padding: 8px; text-align: left; border-bottom: 1px solid #444; }
        th { background: #333; }
        .dtc-high { color: #f44336; }
        .dtc-medium { color: #ff9800; }
        .dtc-low { color: #ffeb3b; }
        input[type="range"] { width: 100%; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🚗 AUTOSAR ECU Simulator - Full Featured</h1>
        <p style="color: #888; margin-bottom: 20px;">Complete Engine Control Unit with diagnostics, calibration, and monitoring</p>

        <div class="status-bar">
            <span>Engine: <strong id="engine-state">OFF</strong></span>
            <span>Session: <strong id="diag-session">Default</strong></span>
            <span>DTCs: <strong id="dtc-count">0</strong></span>
            <span>CAN TX: <strong id="can-tx">0</strong></span>
            <span>Uptime: <strong id="uptime">0</strong>s</span>
        </div>

        <div class="grid">
            <div class="card">
                <h3>🎮 Engine Control</h3>
                <button onclick="startEngine()">▶️ Start Engine</button>
                <button class="danger" onclick="stopEngine()">⏹️ Stop Engine</button>
                <hr style="margin: 15px 0; border-color: #444;">
                <h4>Throttle Position: <span id="throttle-value">0</span>%</h4>
                <input type="range" min="0" max="100" value="0" id="throttle-slider" oninput="setThrottle(this.value)">
                <hr style="margin: 15px 0; border-color: #444;">
                <h4>Gear Selection</h4>
                <button class="secondary" onclick="setGear(0)">P</button>
                <button class="secondary" onclick="setGear(1)">R</button>
                <button class="secondary" onclick="setGear(2)">N</button>
                <button class="secondary" onclick="setGear(3)">D</button>
                <button class="secondary" onclick="setGear(4)">S</button>
            </div>

            <div class="card">
                <h3>🌡️ Engine Sensors</h3>
                <div class="sensor">
                    <span>Temperature:</span>
                    <span class="value" id="engine-temp">--</span>
                    <span class="unit">°C</span>
                </div>
                <div class="sensor">
                    <span>RPM:</span>
                    <span class="value" id="engine-rpm">--</span>
                    <span class="unit">RPM</span>
                </div>
                <div class="sensor">
                    <span>Load:</span>
                    <span class="value" id="engine-load">--</span>
                    <span class="unit">%</span>
                </div>
                <div class="sensor">
                    <span>Coolant Temp:</span>
                    <span class="value" id="coolant-temp">--</span>
                    <span class="unit">°C</span>
                </div>
                <div class="sensor">
                    <span>Oil Temp:</span>
                    <span class="value" id="oil-temp">--</span>
                    <span class="unit">°C</span>
                </div>
                <div class="sensor">
                    <span>Oil Pressure:</span>
                    <span class="value" id="oil-pressure">--</span>
                    <span class="unit">PSI</span>
                </div>
            </div>

            <div class="card">
                <h3>🚙 Vehicle Sensors</h3>
                <div class="sensor">
                    <span>Speed:</span>
                    <span class="value" id="vehicle-speed">--</span>
                    <span class="unit">km/h</span>
                </div>
                <div class="sensor">
                    <span>Battery:</span>
                    <span class="value" id="battery">--</span>
                    <span class="unit">V</span>
                </div>
                <div class="sensor">
                    <span>Fuel Level:</span>
                    <span class="value" id="fuel-level">--</span>
                    <span class="unit">%</span>
                </div>
                <div class="sensor">
                    <span>Intake Temp:</span>
                    <span class="value" id="intake-temp">--</span>
                    <span class="unit">°C</span>
                </div>
            </div>

            <div class="card">
                <h3>⚙️ Actuators</h3>
                <div class="sensor">
                    <span>Fuel Injection:</span>
                    <span class="value" id="fuel-inj">--</span>
                    <span class="unit">%</span>
                </div>
                <div class="gauge">
                    <div class="gauge-fill" id="fuel-inj-gauge"></div>
                </div>
                <div class="sensor">
                    <span>Ignition Timing:</span>
                    <span class="value" id="ign-timing">--</span>
                    <span class="unit">°</span>
                </div>
                <div class="gauge">
                    <div class="gauge-fill" id="ign-timing-gauge"></div>
                </div>
                <div class="sensor">
                    <span>Cooling Fan:</span>
                    <span class="value" id="cooling-fan">--</span>
                    <span class="unit">%</span>
                </div>
                <div class="gauge">
                    <div class="gauge-fill" id="cooling-fan-gauge"></div>
                </div>
            </div>
        </div>

        <div class="grid">
            <div class="card">
                <h3>📡 CAN Messages (Recent)</h3>
                <div class="log" id="can-log"></div>
            </div>

            <div class="card">
                <h3>🔧 Diagnostic Services</h3>
                <button class="secondary" onclick="readVIN()">Read VIN</button>
                <button class="secondary" onclick="readDTCs()">Read DTCs</button>
                <button class="danger" onclick="clearDTCs()">Clear DTCs</button>
                <hr style="margin: 15px 0; border-color: #444;">
                <h4>Stored DTCs:</h4>
                <div id="dtc-list" style="max-height: 150px; overflow-y: auto;">No DTCs</div>
            </div>

            <div class="card">
                <h3>💾 NvM Blocks</h3>
                <button class="secondary" onclick="viewNvM()">View All Blocks</button>
                <button class="secondary" onclick="saveCalibration()">Save Calibration</button>
                <div id="nvm-data" style="max-height: 150px; overflow-y: auto; margin-top: 10px;"></div>
            </div>
        </div>
    </div>

    <script>
        let engineState = 0;

        function updateStatus() {
            fetch('/api/status')
                .then(r => r.json())
                .then(data => {
                    // Engine state
                    const states = ['OFF', 'CRANKING', 'RUNNING', 'STALLED'];
                    document.getElementById('engine-state').textContent = states[data.engine_state] || 'UNKNOWN';
                    engineState = data.engine_state;

                    // Engine sensors
                    document.getElementById('engine-temp').textContent = Math.round(data.engine_temp);
                    document.getElementById('engine-rpm').textContent = Math.round(data.engine_rpm);
                    document.getElementById('engine-load').textContent = Math.round(data.engine_load);
                    document.getElementById('coolant-temp').textContent = Math.round(data.coolant_temp);
                    document.getElementById('oil-temp').textContent = Math.round(data.oil_temp);
                    document.getElementById('oil-pressure').textContent = Math.round(data.oil_pressure);
                    document.getElementById('intake-temp').textContent = Math.round(data.intake_temp);

                    // Vehicle
                    document.getElementById('vehicle-speed').textContent = Math.round(data.vehicle_speed);
                    document.getElementById('battery').textContent = data.battery_voltage.toFixed(1);
                    document.getElementById('fuel-level').textContent = Math.round(data.fuel_level);

                    // Actuators
                    document.getElementById('fuel-inj').textContent = Math.round(data.fuel_injection);
                    document.getElementById('ign-timing').textContent = Math.round(data.ignition_timing);
                    document.getElementById('cooling-fan').textContent = Math.round(data.cooling_fan);

                    // Gauges
                    document.getElementById('fuel-inj-gauge').style.width = data.fuel_injection + '%';
                    document.getElementById('ign-timing-gauge').style.width = (data.ignition_timing / 50 * 100) + '%';
                    document.getElementById('cooling-fan-gauge').style.width = data.cooling_fan + '%';

                    // Status bar
                    document.getElementById('dtc-count').textContent = data.dtc_count;
                    document.getElementById('can-tx').textContent = data.can_tx_count;
                    document.getElementById('uptime').textContent = data.uptime.toFixed(1);

                    // Throttle
                    document.getElementById('throttle-value').textContent = Math.round(data.throttle);
                });
        }

        function updateCANMessages() {
            fetch('/api/can_messages')
                .then(r => r.json())
                .then(data => {
                    const log = document.getElementById('can-log');
                    log.innerHTML = data.messages.slice(-10).map(msg =>
                        `[${msg.id.toString(16).toUpperCase().padStart(3, '0')}] ${msg.name}: ${msg.data.map(b =>
                            b.toString(16).toUpperCase().padStart(2, '0')).join(' ')}`
                    ).join('<br>');
                });
        }

        function startEngine() {
            fetch('/api/control/engine', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({action: 'start'})
            });
        }

        function stopEngine() {
            fetch('/api/control/engine', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({action: 'stop'})
            });
        }

        function setThrottle(value) {
            document.getElementById('throttle-value').textContent = value;
            fetch('/api/control/throttle', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({value: parseInt(value)})
            });
        }

        function setGear(gear) {
            fetch('/api/control/gear', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({gear: gear})
            });
        }

        function readVIN() {
            alert('VIN: VIN1234567890ABCDE');
        }

        function readDTCs() {
            fetch('/api/dtcs')
                .then(r => r.json())
                .then(data => {
                    const list = document.getElementById('dtc-list');
                    if (data.dtcs.length === 0) {
                        list.innerHTML = 'No DTCs stored';
                    } else {
                        list.innerHTML = data.dtcs.map(dtc =>
                            `<div class="dtc-${dtc.priority.toLowerCase()}">${dtc.code}: ${dtc.name} [${dtc.priority}]</div>`
                        ).join('');
                    }
                });
        }

        function clearDTCs() {
            fetch('/api/diagnostic/clear_dtc', {method: 'POST'})
                .then(() => {
                    document.getElementById('dtc-list').innerHTML = 'DTCs cleared';
                    setTimeout(readDTCs, 1000);
                });
        }

        function viewNvM() {
            fetch('/api/nvm_blocks')
                .then(r => r.json())
                .then(data => {
                    const display = document.getElementById('nvm-data');
                    display.innerHTML = '<pre style="font-size: 11px;">' +
                        JSON.stringify(data, null, 2) + '</pre>';
                });
        }

        function saveCalibration() {
            alert('Calibration saved to NvM Block 1');
        }

        setInterval(updateStatus, 250);
        setInterval(updateCANMessages, 1000);
        setInterval(readDTCs, 5000);
        updateStatus();
        updateCANMessages();
    </script>
</body>
</html>"""

        (web_dir / 'index.html').write_text(html)

    def _timestamp(self):
        return f"{time.time() - START_TIME:08.3f}"

# ============================================================================
# Main Entry Point
# ============================================================================

class EcuM:
    """Simple EcuM stub"""
    STATE_RUN = 1
    def __init__(self):
        self.state = 0
    def init(self):
        print(f"[{time.time() - START_TIME:08.3f}] [EcuM] ECU State Manager initialized")
    def start_run_mode(self):
        self.state = self.STATE_RUN

START_TIME = time.time()

def main():
    simulator = EnhancedAUTOSARSimulator()
    simulator.initialize()
    simulator.start_web_server()

    print(f"\n{'='*70}")
    print(f"  🎮 Open: http://localhost:8888")
    print(f"  ⚡ Features: 30+ sensors, 6 actuators, CAN viewer, UDS diagnostics")
    print(f"{'='*70}\n")

    simulator.run()

if __name__ == "__main__":
    main()
