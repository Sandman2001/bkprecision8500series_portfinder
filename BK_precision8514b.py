#!/usr/bin/env python3
"""
BK Precision 8514B Electronic Load Interface Script
==================================================

This script provides comprehensive interface capabilities for the BK Precision 8514B
electronic load device, including:
- USB/Serial port scanning with multiple baud rates
- SCPI command interface for device identification and control
- Connection testing and response handling
- Device reset and ping functionality

Hardware: BK Precision 8514B (1200W, 120V/240A Electronic Load)
Interface: USB (Virtual COM Port) using SCPI commands
Author: Test Engineering Assistant
Date: 2025

Usage:
    python BK_precision8514b.py
"""

import serial
import serial.tools.list_ports
import time
import sys
import re
from typing import List, Optional, Dict, Tuple

class BKPrecision8514B:
    """
    Interface class for BK Precision 8514B Electronic Load
    
    The BK Precision 8514B uses SCPI (Standard Commands for Programmable Instruments)
    over a USB virtual serial port interface.
    """
    
    # Common baud rates for BK Precision devices (most common first)
    BAUD_RATES = [9600, 19200, 38400, 57600, 115200, 4800, 2400, 1200]
    
    # SCPI Commands for BK Precision 8514B
    SCPI_COMMANDS = {
        'identification': '*IDN?',
        'reset': '*RST',
        'clear_status': '*CLS',
        'operation_complete': '*OPC?',
        'self_test': '*TST?',
        'wait_complete': '*WAI',
        'get_errors': 'SYST:ERR?',
        'get_status': 'STAT:OPER?',
        'input_on': 'INP ON',
        'input_off': 'INP OFF',
        'input_state': 'INP?',
        'measure_voltage': 'MEAS:VOLT?',
        'measure_current': 'MEAS:CURR?',
        'measure_power': 'MEAS:POW?',
        'set_current': 'CURR {}',
        'get_current': 'CURR?',
        'set_voltage': 'VOLT {}',
        'get_voltage': 'VOLT?',
        'set_mode_cc': 'FUNC CC',
        'set_mode_cv': 'FUNC CV',
        'set_mode_cr': 'FUNC CR',
        'set_mode_cp': 'FUNC CP',
        'get_mode': 'FUNC?'
    }
    
    def __init__(self, timeout: float = 2.0):
        """
        Initialize the BK Precision 8514B interface
        
        Args:
            timeout: Serial communication timeout in seconds
        """
        self.serial_connection: Optional[serial.Serial] = None
        self.timeout = timeout
        self.device_info = {}
        self.connected_port = None
        self.connected_baud = None
        
    def scan_ports(self) -> List[Dict[str, str]]:
        """
        Scan for available USB/Serial ports
        
        Returns:
            List of dictionaries containing port information
        """
        print("Scanning for available USB/Serial ports...")
        ports = []
        
        available_ports = serial.tools.list_ports.comports()
        
        for port in available_ports:
            port_info = {
                'device': port.device,
                'description': port.description,
                'hwid': port.hwid,
                'manufacturer': getattr(port, 'manufacturer', 'Unknown'),
                'product': getattr(port, 'product', 'Unknown'),
                'vid': getattr(port, 'vid', None),
                'pid': getattr(port, 'pid', None)
            }
            ports.append(port_info)
            
            print(f"Found port: {port.device}")
            print(f"  Description: {port.description}")
            print(f"  Hardware ID: {port.hwid}")
            if hasattr(port, 'manufacturer'):
                print(f"  Manufacturer: {port.manufacturer}")
            if hasattr(port, 'product'):
                print(f"  Product: {port.product}")
            print()
            
        if not ports:
            print("No USB/Serial ports found!")
            
        return ports
    
    def test_connection(self, port: str, baud_rate: int) -> bool:
        """
        Test connection to a specific port and baud rate
        
        Args:
            port: Serial port device name
            baud_rate: Baud rate to test
            
        Returns:
            True if connection successful, False otherwise
        """
        try:
            print(f"Testing connection on {port} at {baud_rate} baud...")
            
            # Try to open serial connection
            ser = serial.Serial(
                port=port,
                baudrate=baud_rate,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=self.timeout,
                xonxoff=False,
                rtscts=False,
                dsrdtr=False
            )
            
            # Clear any existing data
            ser.flushInput()
            ser.flushOutput()
            time.sleep(0.1)
            
            # Send identification query
            command = self.SCPI_COMMANDS['identification'] + '\n'
            ser.write(command.encode('ascii'))
            time.sleep(0.5)
            
            # Try to read response
            response = ser.readline().decode('ascii', errors='ignore').strip()
            
            ser.close()
            
            if response and ('BK' in response.upper() or 'PRECISION' in response.upper()):
                print(f"✓ Device responded: {response}")
                return True
            elif response:
                print(f"✗ Unknown device responded: {response}")
                return False
            else:
                print(f"✗ No response received")
                return False
                
        except serial.SerialException as e:
            print(f"✗ Serial error: {e}")
            return False
        except Exception as e:
            print(f"✗ Unexpected error: {e}")
            return False
    
    def connect(self, port: Optional[str] = None, baud_rate: Optional[int] = None) -> bool:
        """
        Connect to the BK Precision 8514B device
        
        Args:
            port: Specific port to connect to (if None, will scan all ports)
            baud_rate: Specific baud rate (if None, will try all common rates)
            
        Returns:
            True if connection successful, False otherwise
        """
        if self.serial_connection and self.serial_connection.is_open:
            print("Already connected to device")
            return True
            
        ports_to_test = []
        
        if port:
            ports_to_test = [{'device': port}]
        else:
            ports_to_test = self.scan_ports()
            
        if not ports_to_test:
            print("No ports available for testing")
            return False
            
        baud_rates = [baud_rate] if baud_rate else self.BAUD_RATES
        
        print(f"Testing {len(ports_to_test)} port(s) with {len(baud_rates)} baud rate(s)...")
        
        for port_info in ports_to_test:
            port_name = port_info['device']
            
            for baud in baud_rates:
                if self.test_connection(port_name, baud):
                    try:
                        # Establish permanent connection
                        self.serial_connection = serial.Serial(
                            port=port_name,
                            baudrate=baud,
                            bytesize=serial.EIGHTBITS,
                            parity=serial.PARITY_NONE,
                            stopbits=serial.STOPBITS_ONE,
                            timeout=self.timeout,
                            xonxoff=False,
                            rtscts=False,
                            dsrdtr=False
                        )
                        
                        self.connected_port = port_name
                        self.connected_baud = baud
                        
                        print(f"✓ Successfully connected to {port_name} at {baud} baud")
                        
                        # Get device information
                        self.get_device_info()
                        return True
                        
                    except Exception as e:
                        print(f"✗ Failed to establish permanent connection: {e}")
                        continue
        
        print("✗ Failed to connect to any BK Precision device")
        return False
    
    def disconnect(self):
        """Disconnect from the device"""
        if self.serial_connection and self.serial_connection.is_open:
            self.serial_connection.close()
            print(f"Disconnected from {self.connected_port}")
        self.serial_connection = None
        self.connected_port = None
        self.connected_baud = None
    
    def send_command(self, command: str, expect_response: bool = False) -> Optional[str]:
        """
        Send a SCPI command to the device
        
        Args:
            command: SCPI command to send
            expect_response: Whether to wait for and return a response
            
        Returns:
            Response string if expect_response=True, None otherwise
        """
        if not self.serial_connection or not self.serial_connection.is_open:
            print("✗ Not connected to device")
            return None
            
        try:
            # Clear buffers
            self.serial_connection.flushInput()
            self.serial_connection.flushOutput()
            
            # Send command
            cmd_bytes = (command + '\n').encode('ascii')
            self.serial_connection.write(cmd_bytes)
            
            print(f"Sent: {command}")
            
            if expect_response:
                time.sleep(0.2)  # Give device time to process
                response = self.serial_connection.readline().decode('ascii', errors='ignore').strip()
                if response:
                    print(f"Response: {response}")
                    return response
                else:
                    print("No response received")
                    return None
            
            return None
            
        except Exception as e:
            print(f"✗ Error sending command '{command}': {e}")
            return None
    
    def get_device_info(self) -> Dict[str, str]:
        """
        Get device identification information
        
        Returns:
            Dictionary containing device information
        """
        print("\n=== Getting Device Information ===")
        
        # Get identification
        idn_response = self.send_command(self.SCPI_COMMANDS['identification'], expect_response=True)
        if idn_response:
            # Parse IDN response: Manufacturer,Model,Serial,Firmware
            parts = idn_response.split(',')
            if len(parts) >= 4:
                self.device_info = {
                    'manufacturer': parts[0].strip(),
                    'model': parts[1].strip(),
                    'serial_number': parts[2].strip(),
                    'firmware_version': parts[3].strip(),
                    'full_identification': idn_response
                }
            else:
                self.device_info = {'full_identification': idn_response}
        
        # Get operation complete status
        opc_response = self.send_command(self.SCPI_COMMANDS['operation_complete'], expect_response=True)
        if opc_response:
            self.device_info['operation_complete'] = opc_response
        
        # Get any system errors
        err_response = self.send_command(self.SCPI_COMMANDS['get_errors'], expect_response=True)
        if err_response:
            self.device_info['system_errors'] = err_response
        
        # Display device information
        print("\nDevice Information:")
        for key, value in self.device_info.items():
            print(f"  {key.replace('_', ' ').title()}: {value}")
        
        return self.device_info
    
    def ping_device(self) -> bool:
        """
        Ping the device to verify communication
        
        Returns:
            True if device responds correctly, False otherwise
        """
        print("\n=== Pinging Device ===")
        
        # Send identification query
        response = self.send_command(self.SCPI_COMMANDS['identification'], expect_response=True)
        
        if response and 'BK' in response.upper():
            print("✓ Device ping successful")
            return True
        else:
            print("✗ Device ping failed")
            return False
    
    def reset_device(self) -> bool:
        """
        Reset the device to default state
        
        Returns:
            True if reset successful, False otherwise
        """
        print("\n=== Resetting Device ===")
        
        # Send reset command
        self.send_command(self.SCPI_COMMANDS['reset'])
        
        # Wait for reset to complete
        print("Waiting for reset to complete...")
        time.sleep(3)
        
        # Clear status
        self.send_command(self.SCPI_COMMANDS['clear_status'])
        
        # Verify device is responsive
        if self.ping_device():
            print("✓ Device reset successful")
            return True
        else:
            print("✗ Device reset failed or device not responding")
            return False
    
    def get_status(self) -> Dict[str, str]:
        """
        Get comprehensive device status
        
        Returns:
            Dictionary containing status information
        """
        print("\n=== Getting Device Status ===")
        status = {}
        
        # Get input state
        input_state = self.send_command(self.SCPI_COMMANDS['input_state'], expect_response=True)
        if input_state:
            status['input_enabled'] = input_state
        
        # Get current mode
        mode = self.send_command(self.SCPI_COMMANDS['get_mode'], expect_response=True)
        if mode:
            status['operating_mode'] = mode
        
        # Get current setpoint
        current_set = self.send_command(self.SCPI_COMMANDS['get_current'], expect_response=True)
        if current_set:
            status['current_setpoint'] = current_set
        
        # Get voltage setpoint
        voltage_set = self.send_command(self.SCPI_COMMANDS['get_voltage'], expect_response=True)
        if voltage_set:
            status['voltage_setpoint'] = voltage_set
        
        # Get measurements
        voltage_meas = self.send_command(self.SCPI_COMMANDS['measure_voltage'], expect_response=True)
        if voltage_meas:
            status['measured_voltage'] = voltage_meas
        
        current_meas = self.send_command(self.SCPI_COMMANDS['measure_current'], expect_response=True)
        if current_meas:
            status['measured_current'] = current_meas
        
        power_meas = self.send_command(self.SCPI_COMMANDS['measure_power'], expect_response=True)
        if power_meas:
            status['measured_power'] = power_meas
        
        # Display status
        print("\nDevice Status:")
        for key, value in status.items():
            print(f"  {key.replace('_', ' ').title()}: {value}")
        
        return status
    
    def run_comprehensive_test(self):
        """
        Run a comprehensive test sequence
        """
        print("\n" + "="*60)
        print("BK PRECISION 8514B COMPREHENSIVE TEST SEQUENCE")
        print("="*60)
        
        # Test 1: Device Communication
        print("\n1. Testing Device Communication...")
        if not self.ping_device():
            print("✗ Communication test failed!")
            return False
        
        # Test 2: Get Device Information
        print("\n2. Retrieving Device Information...")
        self.get_device_info()
        
        # Test 3: Get Current Status
        print("\n3. Getting Current Device Status...")
        self.get_status()
        
        # Test 4: Test Basic Commands
        print("\n4. Testing Basic Commands...")
        
        # Ensure input is off for safety
        print("Ensuring input is disabled for safety...")
        self.send_command(self.SCPI_COMMANDS['input_off'])
        time.sleep(0.5)
        
        # Set to constant current mode
        print("Setting to Constant Current (CC) mode...")
        self.send_command(self.SCPI_COMMANDS['set_mode_cc'])
        time.sleep(0.5)
        
        # Set a safe current level (1A)
        print("Setting current to 1.0A...")
        self.send_command(self.SCPI_COMMANDS['set_current'].format('1.0'))
        time.sleep(0.5)
        
        # Verify settings
        mode = self.send_command(self.SCPI_COMMANDS['get_mode'], expect_response=True)
        current = self.send_command(self.SCPI_COMMANDS['get_current'], expect_response=True)
        
        print(f"Verified Mode: {mode}")
        print(f"Verified Current: {current}")
        
        # Test 5: Error Check
        print("\n5. Checking for System Errors...")
        errors = self.send_command(self.SCPI_COMMANDS['get_errors'], expect_response=True)
        if errors and '0,"No error"' in errors:
            print("✓ No system errors detected")
        else:
            print(f"⚠ System errors detected: {errors}")
        
        print("\n" + "="*60)
        print("COMPREHENSIVE TEST COMPLETED")
        print("="*60)
        
        return True

def main():
    """
    Main function to demonstrate BK Precision 8514B interface
    """
    print("BK Precision 8514B Electronic Load Interface")
    print("=" * 50)
    
    # Create device interface
    device = BKPrecision8514B(timeout=2.0)
    
    try:
        # Attempt to connect to device
        print("Attempting to connect to BK Precision 8514B...")
        
        if device.connect():
            print(f"✓ Connected successfully!")
            print(f"  Port: {device.connected_port}")
            print(f"  Baud Rate: {device.connected_baud}")
            
            # Run comprehensive test
            device.run_comprehensive_test()
            
            # Keep connection open for manual commands
            print("\n" + "="*50)
            print("Connection established. You can now send manual commands.")
            print("Available SCPI commands:")
            for name, cmd in device.SCPI_COMMANDS.items():
                print(f"  {name}: {cmd}")
            
            print("\nType 'quit' to exit, or enter SCPI commands directly:")
            
            while True:
                try:
                    user_input = input("SCPI> ").strip()
                    
                    if user_input.lower() in ['quit', 'exit', 'q']:
                        break
                    
                    if not user_input:
                        continue
                    
                    # Check if command expects response (ends with ?)
                    expect_response = user_input.endswith('?')
                    
                    # Send command
                    response = device.send_command(user_input, expect_response=expect_response)
                    
                except KeyboardInterrupt:
                    print("\nExiting...")
                    break
                except Exception as e:
                    print(f"Error: {e}")
        
        else:
            print("✗ Failed to connect to BK Precision 8514B")
            print("\nTroubleshooting tips:")
            print("1. Ensure the device is powered on")
            print("2. Check USB cable connection")
            print("3. Install proper USB drivers if needed")
            print("4. Verify the device is BK Precision 8514B")
            print("5. Check Windows Device Manager for COM port")
            return 1
    
    except KeyboardInterrupt:
        print("\nOperation cancelled by user")
    except Exception as e:
        print(f"Unexpected error: {e}")
        return 1
    finally:
        # Clean up
        device.disconnect()
        print("Disconnected from device")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
