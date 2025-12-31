#!/usr/bin/env python3
"""
AUTOSAR Configuration Studio - Web-Based Arctic Studio Alternative
===================================================================

Features:
- ARXML Configuration Editor
- BSW Module Configuration
- RTE Code Generator
- Communication Matrix Viewer
- OS Task Configuration
- Port/Signal Mapping
- Memory Layout Viewer
- Build System Integration
- Debug Output Viewer

Similar to Arctic Studio but web-based for easy access.
"""

import http.server
import socketserver
import json
import os
import sys
from datetime import datetime
from enum import Enum
import threading
import time
import xml.etree.ElementTree as ET
from xml.dom import minidom

PORT = 9000

class ModuleState(Enum):
    NOT_CONFIGURED = 0
    CONFIGURED = 1
    GENERATED = 2
    BUILT = 3

class AutosarConfigStudio:
    """Main configuration studio managing all AUTOSAR artifacts"""

    def __init__(self):
        self.project_name = "MyAUTOSARProject"
        self.project_dir = f"./projects/{self.project_name}"
        self.arxml_dir = f"{self.project_dir}/config"
        self.generated_dir = f"{self.project_dir}/generated"
        self.build_dir = f"{self.project_dir}/build"

        # Create directories
        os.makedirs(self.arxml_dir, exist_ok=True)
        os.makedirs(self.generated_dir, exist_ok=True)
        os.makedirs(self.build_dir, exist_ok=True)

        # BSW Module Configuration
        self.bsw_modules = {
            'EcuM': {'state': ModuleState.NOT_CONFIGURED, 'params': {}},
            'Os': {'state': ModuleState.NOT_CONFIGURED, 'params': {}},
            'Com': {'state': ModuleState.NOT_CONFIGURED, 'params': {}},
            'CanIf': {'state': ModuleState.NOT_CONFIGURED, 'params': {}},
            'CanTp': {'state': ModuleState.NOT_CONFIGURED, 'params': {}},
            'Dcm': {'state': ModuleState.NOT_CONFIGURED, 'params': {}},
            'Dem': {'state': ModuleState.NOT_CONFIGURED, 'params': {}},
            'NvM': {'state': ModuleState.NOT_CONFIGURED, 'params': {}},
            'Fee': {'state': ModuleState.NOT_CONFIGURED, 'params': {}},
            'Fls': {'state': ModuleState.NOT_CONFIGURED, 'params': {}},
        }

        # RTE Configuration
        self.rte_ports = []
        self.rte_interfaces = []
        self.rte_components = []

        # Communication Matrix
        self.can_messages = []
        self.can_signals = []

        # OS Tasks
        self.os_tasks = []

        # Build log
        self.build_log = []

        # Debug messages
        self.debug_messages = []

        print(f"[Studio] Initialized AUTOSAR Configuration Studio")
        print(f"[Studio] Project: {self.project_name}")
        print(f"[Studio] Directory: {self.project_dir}")

    def configure_ecum(self, params):
        """Configure ECU Manager"""
        default_config = {
            'EcuMMainFunctionPeriod': 10,
            'EcuMRunMinimumDuration': 5000,
            'EcuMNvMReadAllTimeout': 10000,
            'EcuMNvMWriteAllTimeout': 10000,
            'EcuMDefaultShutdownTarget': 'RESET'
        }
        default_config.update(params)
        self.bsw_modules['EcuM']['params'] = default_config
        self.bsw_modules['EcuM']['state'] = ModuleState.CONFIGURED
        return default_config

    def configure_os(self, params):
        """Configure Operating System"""
        default_config = {
            'OsTickFrequency': 1000,  # 1ms
            'OsNumberOfCores': 1,
            'OsStackMonitoring': True,
            'OsUseGetServiceId': True,
            'OsUseParameterAccess': True
        }
        default_config.update(params)
        self.bsw_modules['Os']['params'] = default_config
        self.bsw_modules['Os']['state'] = ModuleState.CONFIGURED
        return default_config

    def configure_com(self, params):
        """Configure Communication Stack"""
        default_config = {
            'ComMainFunctionPeriodRx': 5,
            'ComMainFunctionPeriodTx': 5,
            'ComVersionInfoApi': True,
            'ComConfigurationUseDet': True
        }
        default_config.update(params)
        self.bsw_modules['Com']['params'] = default_config
        self.bsw_modules['Com']['state'] = ModuleState.CONFIGURED
        return default_config

    def add_os_task(self, task):
        """Add OS Task Configuration"""
        task_config = {
            'name': task.get('name', 'Task'),
            'priority': task.get('priority', 1),
            'stack_size': task.get('stack_size', 512),
            'autostart': task.get('autostart', True),
            'activation': task.get('activation', 1),
            'schedule': task.get('schedule', 'FULL'),
            'events': task.get('events', [])
        }
        self.os_tasks.append(task_config)
        return task_config

    def add_rte_component(self, component):
        """Add RTE Software Component"""
        swc = {
            'name': component.get('name', 'Component'),
            'type': component.get('type', 'APPLICATION'),
            'ports': component.get('ports', []),
            'runnables': component.get('runnables', [])
        }
        self.rte_components.append(swc)
        return swc

    def add_rte_port(self, port):
        """Add RTE Port"""
        port_config = {
            'name': port.get('name', 'Port'),
            'type': port.get('type', 'SENDER'),
            'interface': port.get('interface', 'Interface'),
            'component': port.get('component', 'Component')
        }
        self.rte_ports.append(port_config)
        return port_config

    def add_can_message(self, message):
        """Add CAN Message to Communication Matrix"""
        msg_config = {
            'id': message.get('id', 0x100),
            'name': message.get('name', 'Message'),
            'dlc': message.get('dlc', 8),
            'cycle_time': message.get('cycle_time', 100),
            'sender': message.get('sender', 'ECU1'),
            'receivers': message.get('receivers', []),
            'signals': []
        }
        self.can_messages.append(msg_config)
        return msg_config

    def add_can_signal(self, signal):
        """Add CAN Signal"""
        sig_config = {
            'name': signal.get('name', 'Signal'),
            'message_id': signal.get('message_id', 0x100),
            'start_bit': signal.get('start_bit', 0),
            'length': signal.get('length', 8),
            'byte_order': signal.get('byte_order', 'LITTLE_ENDIAN'),
            'value_type': signal.get('value_type', 'UNSIGNED'),
            'factor': signal.get('factor', 1.0),
            'offset': signal.get('offset', 0.0),
            'unit': signal.get('unit', '')
        }
        self.can_signals.append(sig_config)
        return sig_config

    def generate_arxml(self, module_name):
        """Generate ARXML configuration file for a module"""
        root = ET.Element('AUTOSAR')
        root.set('xmlns', 'http://autosar.org/schema/r4.0')
        root.set('xmlns:xsi', 'http://www.w3.org/2001/XMLSchema-instance')

        # AR-PACKAGES
        packages = ET.SubElement(root, 'AR-PACKAGES')
        package = ET.SubElement(packages, 'AR-PACKAGE')
        short_name = ET.SubElement(package, 'SHORT-NAME')
        short_name.text = module_name

        # Module Configuration
        elements = ET.SubElement(package, 'ELEMENTS')
        module_config = ET.SubElement(elements, f'{module_name.upper()}-MODULE-CONFIGURATION')

        # Add parameters
        if module_name in self.bsw_modules:
            params = self.bsw_modules[module_name]['params']
            for key, value in params.items():
                param = ET.SubElement(module_config, 'PARAMETER')
                param_name = ET.SubElement(param, 'SHORT-NAME')
                param_name.text = key
                param_value = ET.SubElement(param, 'VALUE')
                param_value.text = str(value)

        # Pretty print
        xml_str = ET.tostring(root, encoding='unicode')
        dom = minidom.parseString(xml_str)
        pretty_xml = dom.toprettyxml(indent='  ')

        # Save to file
        arxml_path = f"{self.arxml_dir}/{module_name}.arxml"
        with open(arxml_path, 'w') as f:
            f.write(pretty_xml)

        self.bsw_modules[module_name]['state'] = ModuleState.GENERATED
        self.add_build_log(f"Generated ARXML for {module_name}: {arxml_path}")
        return arxml_path

    def generate_rte_code(self):
        """Generate RTE code from configuration"""
        rte_header = f"""/**
 * Generated RTE Header File
 * Project: {self.project_name}
 * Generated: {datetime.now().isoformat()}
 */

#ifndef RTE_H
#define RTE_H

#include "Std_Types.h"

// RTE Component Types
"""
        # Add component definitions
        for component in self.rte_components:
            rte_header += f"\ntypedef struct {{\n"
            rte_header += f"  // Component: {component['name']}\n"
            for port in component['ports']:
                rte_header += f"  uint8 {port}_data;\n"
            rte_header += f"}} Rte_{component['name']}_Type;\n"

        # Add RTE APIs
        rte_header += "\n// RTE Read APIs\n"
        for port in self.rte_ports:
            if port['type'] == 'RECEIVER':
                rte_header += f"Std_ReturnType Rte_Read_{port['component']}_{port['name']}(uint8* data);\n"

        rte_header += "\n// RTE Write APIs\n"
        for port in self.rte_ports:
            if port['type'] == 'SENDER':
                rte_header += f"Std_ReturnType Rte_Write_{port['component']}_{port['name']}(uint8 data);\n"

        rte_header += "\n#endif /* RTE_H */\n"

        # Save to file
        rte_path = f"{self.generated_dir}/Rte.h"
        with open(rte_path, 'w') as f:
            f.write(rte_header)

        self.add_build_log(f"Generated RTE header: {rte_path}")
        return rte_path

    def generate_com_config(self):
        """Generate COM configuration code"""
        com_config = f"""/**
 * Generated COM Configuration
 * Project: {self.project_name}
 * Generated: {datetime.now().isoformat()}
 */

#include "Com.h"

// CAN Messages Configuration
const ComMessageConfig_t ComMessageConfig[] = {{
"""
        for msg in self.can_messages:
            com_config += f"""  {{
    .messageId = 0x{msg['id']:03X},
    .messageName = "{msg['name']}",
    .dlc = {msg['dlc']},
    .cycleTime = {msg['cycle_time']},
  }},
"""
        com_config += "};\n\n"

        # CAN Signals
        com_config += "// CAN Signals Configuration\n"
        com_config += "const ComSignalConfig_t ComSignalConfig[] = {\n"
        for sig in self.can_signals:
            com_config += f"""  {{
    .signalName = "{sig['name']}",
    .messageId = 0x{sig['message_id']:03X},
    .startBit = {sig['start_bit']},
    .length = {sig['length']},
    .factor = {sig['factor']},
    .offset = {sig['offset']},
  }},
"""
        com_config += "};\n"

        # Save to file
        com_path = f"{self.generated_dir}/Com_Cfg.c"
        with open(com_path, 'w') as f:
            f.write(com_config)

        self.add_build_log(f"Generated COM config: {com_path}")
        return com_path

    def generate_os_config(self):
        """Generate OS configuration code"""
        os_config = f"""/**
 * Generated OS Configuration
 * Project: {self.project_name}
 * Generated: {datetime.now().isoformat()}
 */

#include "Os.h"

// OS Task Configuration
"""
        for task in self.os_tasks:
            os_config += f"""
TASK({task['name']}) {{
  // Priority: {task['priority']}
  // Stack Size: {task['stack_size']}
  // TODO: Implement task logic
  TerminateTask();
}}
"""

        os_config += "\n// OS Task Descriptors\n"
        os_config += "const OsTaskConfig_t OsTaskConfig[] = {\n"
        for task in self.os_tasks:
            os_config += f"""  {{
    .taskName = "{task['name']}",
    .taskPriority = {task['priority']},
    .stackSize = {task['stack_size']},
    .autostart = {str(task['autostart']).lower()},
  }},
"""
        os_config += "};\n"

        # Save to file
        os_path = f"{self.generated_dir}/Os_Cfg.c"
        with open(os_path, 'w') as f:
            f.write(os_config)

        self.add_build_log(f"Generated OS config: {os_path}")
        return os_path

    def add_build_log(self, message):
        """Add message to build log"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'message': message
        }
        self.build_log.append(log_entry)
        print(f"[Build] {message}")

    def add_debug_message(self, level, module, message):
        """Add debug message"""
        debug_entry = {
            'timestamp': datetime.now().isoformat(),
            'level': level,
            'module': module,
            'message': message
        }
        self.debug_messages.append(debug_entry)
        # Keep last 100 messages
        if len(self.debug_messages) > 100:
            self.debug_messages = self.debug_messages[-100:]

    def get_project_status(self):
        """Get overall project status"""
        total_modules = len(self.bsw_modules)
        configured = sum(1 for m in self.bsw_modules.values()
                        if m['state'] != ModuleState.NOT_CONFIGURED)
        generated = sum(1 for m in self.bsw_modules.values()
                       if m['state'] == ModuleState.GENERATED)

        return {
            'project_name': self.project_name,
            'total_modules': total_modules,
            'configured_modules': configured,
            'generated_modules': generated,
            'rte_components': len(self.rte_components),
            'rte_ports': len(self.rte_ports),
            'can_messages': len(self.can_messages),
            'can_signals': len(self.can_signals),
            'os_tasks': len(self.os_tasks),
            'build_log_entries': len(self.build_log)
        }

# Global studio instance
studio = AutosarConfigStudio()

class ConfigStudioHandler(http.server.SimpleHTTPRequestHandler):
    """HTTP request handler for AUTOSAR Configuration Studio"""

    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(self.get_main_page().encode())

        elif self.path == '/api/status':
            self.send_json_response(studio.get_project_status())

        elif self.path == '/api/bsw_modules':
            modules_info = {}
            for name, info in studio.bsw_modules.items():
                modules_info[name] = {
                    'state': info['state'].name,
                    'params': info['params']
                }
            self.send_json_response(modules_info)

        elif self.path == '/api/rte_components':
            self.send_json_response(studio.rte_components)

        elif self.path == '/api/communication_matrix':
            self.send_json_response({
                'messages': studio.can_messages,
                'signals': studio.can_signals
            })

        elif self.path == '/api/os_tasks':
            self.send_json_response(studio.os_tasks)

        elif self.path == '/api/build_log':
            self.send_json_response(studio.build_log)

        elif self.path == '/api/debug_messages':
            self.send_json_response(studio.debug_messages)

        else:
            self.send_error(404)

    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        data = json.loads(post_data.decode())

        if self.path == '/api/configure/ecum':
            result = studio.configure_ecum(data)
            self.send_json_response({'success': True, 'config': result})

        elif self.path == '/api/configure/os':
            result = studio.configure_os(data)
            self.send_json_response({'success': True, 'config': result})

        elif self.path == '/api/configure/com':
            result = studio.configure_com(data)
            self.send_json_response({'success': True, 'config': result})

        elif self.path == '/api/add_os_task':
            result = studio.add_os_task(data)
            self.send_json_response({'success': True, 'task': result})

        elif self.path == '/api/add_rte_component':
            result = studio.add_rte_component(data)
            self.send_json_response({'success': True, 'component': result})

        elif self.path == '/api/add_rte_port':
            result = studio.add_rte_port(data)
            self.send_json_response({'success': True, 'port': result})

        elif self.path == '/api/add_can_message':
            result = studio.add_can_message(data)
            self.send_json_response({'success': True, 'message': result})

        elif self.path == '/api/add_can_signal':
            result = studio.add_can_signal(data)
            self.send_json_response({'success': True, 'signal': result})

        elif self.path == '/api/generate/arxml':
            module_name = data.get('module')
            path = studio.generate_arxml(module_name)
            self.send_json_response({'success': True, 'path': path})

        elif self.path == '/api/generate/rte':
            path = studio.generate_rte_code()
            self.send_json_response({'success': True, 'path': path})

        elif self.path == '/api/generate/com':
            path = studio.generate_com_config()
            self.send_json_response({'success': True, 'path': path})

        elif self.path == '/api/generate/os':
            path = studio.generate_os_config()
            self.send_json_response({'success': True, 'path': path})

        else:
            self.send_error(404)

    def send_json_response(self, data):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def get_main_page(self):
        return """<!DOCTYPE html>
<html>
<head>
    <title>AUTOSAR Configuration Studio</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #1e1e1e;
            color: #d4d4d4;
        }
        .header {
            background: #2d2d30;
            padding: 15px 20px;
            border-bottom: 1px solid #3e3e42;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }
        .header h1 {
            font-size: 20px;
            color: #e0e0e0;
        }
        .project-status {
            font-size: 12px;
            color: #858585;
        }
        .main-container {
            display: flex;
            height: calc(100vh - 60px);
        }
        .sidebar {
            width: 250px;
            background: #252526;
            border-right: 1px solid #3e3e42;
            overflow-y: auto;
        }
        .sidebar-section {
            padding: 10px;
            border-bottom: 1px solid #3e3e42;
        }
        .sidebar-section h3 {
            font-size: 13px;
            color: #cccccc;
            margin-bottom: 8px;
            text-transform: uppercase;
        }
        .sidebar-item {
            padding: 6px 10px;
            margin: 2px 0;
            cursor: pointer;
            border-radius: 3px;
            font-size: 13px;
            display: flex;
            align-items: center;
        }
        .sidebar-item:hover {
            background: #2a2d2e;
        }
        .sidebar-item.active {
            background: #094771;
        }
        .sidebar-item .status-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            margin-right: 8px;
        }
        .status-not-configured { background: #858585; }
        .status-configured { background: #4ec9b0; }
        .status-generated { background: #569cd6; }
        .content-area {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
        }
        .tab-bar {
            display: flex;
            gap: 5px;
            margin-bottom: 20px;
            border-bottom: 1px solid #3e3e42;
        }
        .tab {
            padding: 8px 16px;
            cursor: pointer;
            border-bottom: 2px solid transparent;
            font-size: 13px;
        }
        .tab:hover {
            background: #2a2d2e;
        }
        .tab.active {
            border-bottom-color: #007acc;
            color: #4fc3f7;
        }
        .panel {
            display: none;
            animation: fadeIn 0.3s;
        }
        .panel.active {
            display: block;
        }
        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }
        .config-form {
            background: #2d2d30;
            padding: 20px;
            border-radius: 5px;
            margin-bottom: 20px;
        }
        .form-group {
            margin-bottom: 15px;
        }
        .form-group label {
            display: block;
            margin-bottom: 5px;
            font-size: 13px;
            color: #cccccc;
        }
        .form-group input, .form-group select {
            width: 100%;
            padding: 8px;
            background: #3c3c3c;
            border: 1px solid #555;
            color: #d4d4d4;
            border-radius: 3px;
            font-size: 13px;
        }
        .form-group input:focus, .form-group select:focus {
            outline: none;
            border-color: #007acc;
        }
        .btn {
            padding: 8px 16px;
            background: #0e639c;
            color: white;
            border: none;
            border-radius: 3px;
            cursor: pointer;
            font-size: 13px;
            margin-right: 5px;
        }
        .btn:hover {
            background: #1177bb;
        }
        .btn-success {
            background: #16825d;
        }
        .btn-success:hover {
            background: #1a9870;
        }
        .table {
            width: 100%;
            border-collapse: collapse;
            background: #2d2d30;
            margin-top: 10px;
        }
        .table th, .table td {
            padding: 10px;
            text-align: left;
            border-bottom: 1px solid #3e3e42;
            font-size: 13px;
        }
        .table th {
            background: #3e3e42;
            font-weight: 600;
        }
        .log-container {
            background: #1e1e1e;
            padding: 15px;
            border-radius: 5px;
            max-height: 400px;
            overflow-y: auto;
            font-family: 'Courier New', monospace;
            font-size: 12px;
        }
        .log-entry {
            margin-bottom: 5px;
            padding: 5px;
            border-left: 3px solid #007acc;
            padding-left: 10px;
        }
        .tree-view {
            font-size: 13px;
        }
        .tree-item {
            padding: 5px;
            padding-left: 20px;
            cursor: pointer;
        }
        .tree-item:hover {
            background: #2a2d2e;
        }
        .tree-item.folder::before {
            content: "📁 ";
        }
        .tree-item.file::before {
            content: "📄 ";
        }
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }
        .stat-card {
            background: #2d2d30;
            padding: 15px;
            border-radius: 5px;
            border-left: 3px solid #007acc;
        }
        .stat-card h4 {
            font-size: 12px;
            color: #858585;
            margin-bottom: 5px;
        }
        .stat-card .value {
            font-size: 24px;
            font-weight: bold;
            color: #4fc3f7;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>⚙️ AUTOSAR Configuration Studio</h1>
        <div class="project-status" id="projectStatus">Loading...</div>
    </div>

    <div class="main-container">
        <div class="sidebar">
            <div class="sidebar-section">
                <h3>BSW Modules</h3>
                <div id="bswModuleList"></div>
            </div>
            <div class="sidebar-section">
                <h3>Views</h3>
                <div class="sidebar-item" onclick="switchTab('overview')">📊 Overview</div>
                <div class="sidebar-item" onclick="switchTab('bsw')">🔧 BSW Configuration</div>
                <div class="sidebar-item" onclick="switchTab('rte')">🔄 RTE Generator</div>
                <div class="sidebar-item" onclick="switchTab('comm')">📡 Communication Matrix</div>
                <div class="sidebar-item" onclick="switchTab('os')">⚡ OS Tasks</div>
                <div class="sidebar-item" onclick="switchTab('build')">🔨 Build Log</div>
                <div class="sidebar-item" onclick="switchTab('debug')">🐛 Debug Output</div>
            </div>
        </div>

        <div class="content-area">
            <div id="overview" class="panel active">
                <h2>Project Overview</h2>
                <div class="stats-grid" id="statsGrid"></div>

                <h3 style="margin-top: 30px;">Project Structure</h3>
                <div class="tree-view">
                    <div class="tree-item folder">MyAUTOSARProject</div>
                    <div class="tree-item folder" style="padding-left: 40px;">config/ - ARXML files</div>
                    <div class="tree-item folder" style="padding-left: 40px;">generated/ - Generated code</div>
                    <div class="tree-item folder" style="padding-left: 40px;">build/ - Build artifacts</div>
                </div>
            </div>

            <div id="bsw" class="panel">
                <h2>BSW Module Configuration</h2>
                <div class="tab-bar">
                    <div class="tab active" onclick="switchBswTab('ecum')">EcuM</div>
                    <div class="tab" onclick="switchBswTab('os')">OS</div>
                    <div class="tab" onclick="switchBswTab('com')">COM</div>
                </div>

                <div id="bsw-ecum" class="panel active">
                    <div class="config-form">
                        <h3>ECU Manager Configuration</h3>
                        <div class="form-group">
                            <label>Main Function Period (ms)</label>
                            <input type="number" id="ecum_period" value="10">
                        </div>
                        <div class="form-group">
                            <label>Run Minimum Duration (ms)</label>
                            <input type="number" id="ecum_run_duration" value="5000">
                        </div>
                        <button class="btn btn-success" onclick="configureEcuM()">Configure & Generate</button>
                    </div>
                </div>

                <div id="bsw-os" class="panel">
                    <div class="config-form">
                        <h3>Operating System Configuration</h3>
                        <div class="form-group">
                            <label>Tick Frequency (Hz)</label>
                            <input type="number" id="os_tick_freq" value="1000">
                        </div>
                        <div class="form-group">
                            <label>Number of Cores</label>
                            <input type="number" id="os_cores" value="1">
                        </div>
                        <button class="btn btn-success" onclick="configureOs()">Configure & Generate</button>
                    </div>
                </div>

                <div id="bsw-com" class="panel">
                    <div class="config-form">
                        <h3>Communication Stack Configuration</h3>
                        <div class="form-group">
                            <label>Main Function Period RX (ms)</label>
                            <input type="number" id="com_period_rx" value="5">
                        </div>
                        <div class="form-group">
                            <label>Main Function Period TX (ms)</label>
                            <input type="number" id="com_period_tx" value="5">
                        </div>
                        <button class="btn btn-success" onclick="configureCom()">Configure & Generate</button>
                    </div>
                </div>
            </div>

            <div id="rte" class="panel">
                <h2>RTE Code Generator</h2>
                <div class="config-form">
                    <h3>Add Software Component</h3>
                    <div class="form-group">
                        <label>Component Name</label>
                        <input type="text" id="rte_comp_name" placeholder="EngineControl">
                    </div>
                    <div class="form-group">
                        <label>Component Type</label>
                        <select id="rte_comp_type">
                            <option>APPLICATION</option>
                            <option>SENSOR_ACTUATOR</option>
                            <option>SERVICE</option>
                        </select>
                    </div>
                    <button class="btn" onclick="addRteComponent()">Add Component</button>
                    <button class="btn btn-success" onclick="generateRte()">Generate RTE Code</button>
                </div>

                <h3>Configured Components</h3>
                <table class="table" id="rteComponentTable">
                    <thead>
                        <tr>
                            <th>Name</th>
                            <th>Type</th>
                            <th>Ports</th>
                            <th>Runnables</th>
                        </tr>
                    </thead>
                    <tbody id="rteComponentTableBody"></tbody>
                </table>
            </div>

            <div id="comm" class="panel">
                <h2>Communication Matrix</h2>
                <div class="config-form">
                    <h3>Add CAN Message</h3>
                    <div class="form-group">
                        <label>Message Name</label>
                        <input type="text" id="can_msg_name" placeholder="EngineStatus">
                    </div>
                    <div class="form-group">
                        <label>Message ID (Hex)</label>
                        <input type="text" id="can_msg_id" placeholder="0x100">
                    </div>
                    <div class="form-group">
                        <label>Cycle Time (ms)</label>
                        <input type="number" id="can_msg_cycle" value="100">
                    </div>
                    <button class="btn" onclick="addCanMessage()">Add Message</button>
                    <button class="btn btn-success" onclick="generateCom()">Generate COM Config</button>
                </div>

                <h3>CAN Messages</h3>
                <table class="table" id="canMessageTable">
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Name</th>
                            <th>DLC</th>
                            <th>Cycle (ms)</th>
                            <th>Sender</th>
                        </tr>
                    </thead>
                    <tbody id="canMessageTableBody"></tbody>
                </table>
            </div>

            <div id="os" class="panel">
                <h2>OS Task Configuration</h2>
                <div class="config-form">
                    <h3>Add OS Task</h3>
                    <div class="form-group">
                        <label>Task Name</label>
                        <input type="text" id="os_task_name" placeholder="Task_10ms">
                    </div>
                    <div class="form-group">
                        <label>Priority</label>
                        <input type="number" id="os_task_priority" value="1">
                    </div>
                    <div class="form-group">
                        <label>Stack Size</label>
                        <input type="number" id="os_task_stack" value="512">
                    </div>
                    <button class="btn" onclick="addOsTask()">Add Task</button>
                    <button class="btn btn-success" onclick="generateOs()">Generate OS Config</button>
                </div>

                <h3>Configured Tasks</h3>
                <table class="table" id="osTaskTable">
                    <thead>
                        <tr>
                            <th>Name</th>
                            <th>Priority</th>
                            <th>Stack Size</th>
                            <th>Autostart</th>
                        </tr>
                    </thead>
                    <tbody id="osTaskTableBody"></tbody>
                </table>
            </div>

            <div id="build" class="panel">
                <h2>Build Log</h2>
                <div class="log-container" id="buildLog"></div>
            </div>

            <div id="debug" class="panel">
                <h2>Debug Output</h2>
                <div class="log-container" id="debugLog">
                    <div class="log-entry">Debug messages will appear here...</div>
                </div>
            </div>
        </div>
    </div>

    <script>
        let currentTab = 'overview';
        let currentBswTab = 'ecum';

        function switchTab(tab) {
            document.querySelectorAll('.content-area > .panel').forEach(p => p.classList.remove('active'));
            document.getElementById(tab).classList.add('active');
            currentTab = tab;

            if (tab === 'overview') loadStatus();
            if (tab === 'bsw') loadBswModules();
            if (tab === 'rte') loadRteComponents();
            if (tab === 'comm') loadCommunicationMatrix();
            if (tab === 'os') loadOsTasks();
            if (tab === 'build') loadBuildLog();
        }

        function switchBswTab(tab) {
            document.querySelectorAll('#bsw .tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('#bsw > .panel').forEach(p => p.classList.remove('active'));
            document.querySelector(`#bsw .tab:nth-child(${tab === 'ecum' ? 1 : tab === 'os' ? 2 : 3})`).classList.add('active');
            document.getElementById(`bsw-${tab}`).classList.add('active');
            currentBswTab = tab;
        }

        async function loadStatus() {
            const resp = await fetch('/api/status');
            const status = await resp.json();

            document.getElementById('projectStatus').innerHTML =
                `${status.project_name} | ${status.configured_modules}/${status.total_modules} modules configured`;

            const statsHtml = `
                <div class="stat-card">
                    <h4>BSW Modules</h4>
                    <div class="value">${status.total_modules}</div>
                </div>
                <div class="stat-card">
                    <h4>Configured</h4>
                    <div class="value">${status.configured_modules}</div>
                </div>
                <div class="stat-card">
                    <h4>Generated</h4>
                    <div class="value">${status.generated_modules}</div>
                </div>
                <div class="stat-card">
                    <h4>RTE Components</h4>
                    <div class="value">${status.rte_components}</div>
                </div>
                <div class="stat-card">
                    <h4>CAN Messages</h4>
                    <div class="value">${status.can_messages}</div>
                </div>
                <div class="stat-card">
                    <h4>OS Tasks</h4>
                    <div class="value">${status.os_tasks}</div>
                </div>
            `;
            document.getElementById('statsGrid').innerHTML = statsHtml;
        }

        async function loadBswModules() {
            const resp = await fetch('/api/bsw_modules');
            const modules = await resp.json();

            let html = '';
            for (const [name, info] of Object.entries(modules)) {
                const statusClass = `status-${info.state.toLowerCase().replace('_', '-')}`;
                html += `
                    <div class="sidebar-item">
                        <span class="status-dot ${statusClass}"></span>
                        ${name}
                    </div>
                `;
            }
            document.getElementById('bswModuleList').innerHTML = html;
        }

        async function configureEcuM() {
            const params = {
                EcuMMainFunctionPeriod: parseInt(document.getElementById('ecum_period').value),
                EcuMRunMinimumDuration: parseInt(document.getElementById('ecum_run_duration').value)
            };

            await fetch('/api/configure/ecum', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(params)
            });

            await fetch('/api/generate/arxml', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({module: 'EcuM'})
            });

            alert('EcuM configured and ARXML generated!');
            loadStatus();
            loadBswModules();
        }

        async function configureOs() {
            const params = {
                OsTickFrequency: parseInt(document.getElementById('os_tick_freq').value),
                OsNumberOfCores: parseInt(document.getElementById('os_cores').value)
            };

            await fetch('/api/configure/os', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(params)
            });

            await fetch('/api/generate/arxml', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({module: 'Os'})
            });

            alert('OS configured and ARXML generated!');
            loadStatus();
            loadBswModules();
        }

        async function configureCom() {
            const params = {
                ComMainFunctionPeriodRx: parseInt(document.getElementById('com_period_rx').value),
                ComMainFunctionPeriodTx: parseInt(document.getElementById('com_period_tx').value)
            };

            await fetch('/api/configure/com', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(params)
            });

            await fetch('/api/generate/arxml', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({module: 'Com'})
            });

            alert('COM configured and ARXML generated!');
            loadStatus();
            loadBswModules();
        }

        async function addRteComponent() {
            const component = {
                name: document.getElementById('rte_comp_name').value,
                type: document.getElementById('rte_comp_type').value,
                ports: [],
                runnables: []
            };

            await fetch('/api/add_rte_component', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(component)
            });

            document.getElementById('rte_comp_name').value = '';
            loadRteComponents();
        }

        async function generateRte() {
            await fetch('/api/generate/rte', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({})
            });

            alert('RTE code generated!');
            loadStatus();
        }

        async function loadRteComponents() {
            const resp = await fetch('/api/rte_components');
            const components = await resp.json();

            let html = '';
            for (const comp of components) {
                html += `
                    <tr>
                        <td>${comp.name}</td>
                        <td>${comp.type}</td>
                        <td>${comp.ports.length}</td>
                        <td>${comp.runnables.length}</td>
                    </tr>
                `;
            }
            document.getElementById('rteComponentTableBody').innerHTML = html;
        }

        async function addCanMessage() {
            const message = {
                name: document.getElementById('can_msg_name').value,
                id: parseInt(document.getElementById('can_msg_id').value, 16),
                cycle_time: parseInt(document.getElementById('can_msg_cycle').value),
                dlc: 8,
                sender: 'ECU1',
                receivers: []
            };

            await fetch('/api/add_can_message', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(message)
            });

            document.getElementById('can_msg_name').value = '';
            document.getElementById('can_msg_id').value = '';
            loadCommunicationMatrix();
        }

        async function generateCom() {
            await fetch('/api/generate/com', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({})
            });

            alert('COM configuration generated!');
            loadStatus();
        }

        async function loadCommunicationMatrix() {
            const resp = await fetch('/api/communication_matrix');
            const data = await resp.json();

            let html = '';
            for (const msg of data.messages) {
                html += `
                    <tr>
                        <td>0x${msg.id.toString(16).toUpperCase().padStart(3, '0')}</td>
                        <td>${msg.name}</td>
                        <td>${msg.dlc}</td>
                        <td>${msg.cycle_time}</td>
                        <td>${msg.sender}</td>
                    </tr>
                `;
            }
            document.getElementById('canMessageTableBody').innerHTML = html;
        }

        async function addOsTask() {
            const task = {
                name: document.getElementById('os_task_name').value,
                priority: parseInt(document.getElementById('os_task_priority').value),
                stack_size: parseInt(document.getElementById('os_task_stack').value),
                autostart: true,
                activation: 1,
                schedule: 'FULL'
            };

            await fetch('/api/add_os_task', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(task)
            });

            document.getElementById('os_task_name').value = '';
            loadOsTasks();
        }

        async function generateOs() {
            await fetch('/api/generate/os', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({})
            });

            alert('OS configuration generated!');
            loadStatus();
        }

        async function loadOsTasks() {
            const resp = await fetch('/api/os_tasks');
            const tasks = await resp.json();

            let html = '';
            for (const task of tasks) {
                html += `
                    <tr>
                        <td>${task.name}</td>
                        <td>${task.priority}</td>
                        <td>${task.stack_size}</td>
                        <td>${task.autostart ? 'Yes' : 'No'}</td>
                    </tr>
                `;
            }
            document.getElementById('osTaskTableBody').innerHTML = html;
        }

        async function loadBuildLog() {
            const resp = await fetch('/api/build_log');
            const logs = await resp.json();

            let html = '';
            for (const log of logs.reverse()) {
                html += `<div class="log-entry">[${log.timestamp}] ${log.message}</div>`;
            }
            document.getElementById('buildLog').innerHTML = html || '<div class="log-entry">No build logs yet...</div>';
        }

        // Initialize
        loadStatus();
        loadBswModules();
        setInterval(loadStatus, 5000);
    </script>
</body>
</html>
"""

def main():
    print("="*60)
    print("  AUTOSAR Configuration Studio")
    print("  Web-Based Arctic Studio Alternative")
    print("="*60)
    print()
    print(f"Starting server on port {PORT}...")
    print()
    print(f"Open your browser to: http://localhost:{PORT}")
    print()
    print("Features:")
    print("  - ARXML Configuration Editor")
    print("  - BSW Module Configuration")
    print("  - RTE Code Generator")
    print("  - Communication Matrix")
    print("  - OS Task Configuration")
    print("  - Build System Integration")
    print()
    print("Press Ctrl+C to stop")
    print("="*60)

    with socketserver.TCPServer(("", PORT), ConfigStudioHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\nShutting down...")
            sys.exit(0)

if __name__ == "__main__":
    main()
