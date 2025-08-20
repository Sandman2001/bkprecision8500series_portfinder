# BK Precision 8514B Electronic Load Interface

This Python script provides comprehensive interface capabilities for the **BK Precision 8514B Electronic Load** (1200W, 120V/240A). The script automatically scans USB/serial ports, tests multiple baud rates, and establishes communication using SCPI commands.

## Features

- **Automatic Port Discovery**: Scans all available USB/serial ports
- **Multi-Baud Rate Testing**: Tests common baud rates (9600, 19200, 38400, 57600, 115200, etc.)
- **SCPI Command Interface**: Full support for Standard Commands for Programmable Instruments
- **Device Identification**: Automatically identifies and verifies BK Precision devices
- **Comprehensive Testing**: Built-in test sequences for device validation
- **Interactive Mode**: Manual SCPI command interface for advanced users
- **Safety Features**: Ensures input is disabled during testing for safety

## Hardware Requirements

- **BK Precision 8514B Electronic Load** (or compatible 8500 series model)
- **USB Cable** (typically USB-A to USB-B)
- **Windows/Linux/macOS** with Python 3.7+

## Software Requirements

- Python 3.7 or higher
- PySerial library
- Windows: USB drivers (usually auto-installed)

## Installation

1. **Clone or download** this repository
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
   Or manually install:
   ```bash
   pip install pyserial
   ```

## Usage

### Basic Usage

Simply run the script to automatically detect and connect to your BK Precision 8514B:

```bash
python BK_precision8514b.py
```

### What the Script Does

1. **Scans USB/Serial Ports**: Automatically detects all available COM ports
2. **Tests Connections**: Tries multiple baud rates on each port
3. **Device Identification**: Sends `*IDN?` command to identify BK Precision devices
4. **Establishes Connection**: Creates persistent connection to the device
5. **Runs Tests**: Executes comprehensive test sequence
6. **Interactive Mode**: Allows manual SCPI command input

### Sample Output

```
BK Precision 8514B Electronic Load Interface
==================================================
Scanning for available USB/Serial ports...
Found port: COM3
  Description: USB Serial Port (COM3)
  Hardware ID: USB\VID_0403&PID_6001&REV_0600

Testing connection on COM3 at 9600 baud...
✓ Device responded: B&K Precision Corp.,8514B,123456789,1.0

✓ Successfully connected to COM3 at 9600 baud
  Port: COM3
  Baud Rate: 9600

=== Getting Device Information ===
Sent: *IDN?
Response: B&K Precision Corp.,8514B,123456789,1.0

Device Information:
  Manufacturer: B&K Precision Corp.
  Model: 8514B
  Serial Number: 123456789
  Firmware Version: 1.0
```

## SCPI Commands Supported

The script includes comprehensive SCPI command support:

### Identification & Status
- `*IDN?` - Device identification
- `*RST` - Reset device
- `*CLS` - Clear status
- `*OPC?` - Operation complete query
- `*TST?` - Self test
- `SYST:ERR?` - Get system errors

### Input Control
- `INP ON` - Enable input
- `INP OFF` - Disable input
- `INP?` - Query input state

### Measurements
- `MEAS:VOLT?` - Measure voltage
- `MEAS:CURR?` - Measure current
- `MEAS:POW?` - Measure power

### Settings
- `CURR <value>` - Set current
- `CURR?` - Query current setting
- `VOLT <value>` - Set voltage
- `VOLT?` - Query voltage setting

### Operating Modes
- `FUNC CC` - Constant Current mode
- `FUNC CV` - Constant Voltage mode
- `FUNC CR` - Constant Resistance mode
- `FUNC CP` - Constant Power mode
- `FUNC?` - Query current mode

## Interactive Mode

After connection, you can send SCPI commands directly:

```
SCPI> *IDN?
Sent: *IDN?
Response: B&K Precision Corp.,8514B,123456789,1.0

SCPI> MEAS:VOLT?
Sent: MEAS:VOLT?
Response: 12.345

SCPI> quit
```

## Troubleshooting

### No Devices Found
1. **Check Power**: Ensure the BK Precision 8514B is powered on
2. **USB Connection**: Verify USB cable is properly connected
3. **Drivers**: Install USB drivers if needed (usually automatic on Windows 10+)
4. **Device Manager**: Check Windows Device Manager for COM port listing
5. **Port Access**: Ensure no other software is using the COM port

### Connection Fails
1. **Baud Rate**: The script tests multiple baud rates automatically
2. **USB Cable**: Try a different USB cable
3. **USB Port**: Try a different USB port on your computer
4. **Device Model**: Verify you have a compatible BK Precision model

### Communication Errors
1. **Timeout**: Increase timeout value in the script if needed
2. **Buffer Issues**: The script automatically clears buffers before commands
3. **Command Format**: Ensure SCPI commands are properly formatted

## Safety Notes

⚠️ **IMPORTANT SAFETY INFORMATION** ⚠️

- The script automatically **disables the input** during testing for safety
- Always ensure your **test setup is safe** before enabling the load
- **Never exceed the device ratings**: 120V, 240A, 1200W for the 8514B
- Use appropriate **current-rated cables and connections**
- Follow all **electrical safety procedures** in your lab/workspace

## Compatible Models

This script is designed for the **BK Precision 8514B** but should work with other models in the series:

- **8500 Series**: 8500, 8502, 8510, 8512, 8514, 8518
- **8600 Series**: 8600, 8601, 8602, 8610, 8612, 8614, 8616, 8620, 8622, 8624, 8625
- **8550 Series**: 8550, 8551

## Advanced Usage

### Programmatic Usage

You can also use the `BKPrecision8514B` class in your own Python scripts:

```python
from BK_precision8514b import BKPrecision8514B

# Create device interface
device = BKPrecision8514B(timeout=2.0)

# Connect to device
if device.connect():
    # Get device information
    info = device.get_device_info()
    print(f"Connected to: {info.get('model', 'Unknown')}")
    
    # Set constant current mode with 1A
    device.send_command('FUNC CC')
    device.send_command('CURR 1.0')
    
    # Measure voltage
    voltage = device.send_command('MEAS:VOLT?', expect_response=True)
    print(f"Measured voltage: {voltage}V")
    
    # Disconnect
    device.disconnect()
```

### Custom SCPI Commands

The script supports sending any SCPI command:

```python
# Send custom command
response = device.send_command('SYST:VERS?', expect_response=True)
```

## Technical Details

- **Communication**: USB Virtual COM Port using SCPI protocol
- **Baud Rates Tested**: 9600, 19200, 38400, 57600, 115200, 4800, 2400, 1200
- **Timeout**: 2 seconds default (configurable)
- **Line Termination**: `\n` (Line Feed)
- **Encoding**: ASCII

## License

This software is provided as-is for educational and testing purposes. Use at your own risk and ensure compliance with all safety regulations in your environment.

## Support

For issues with this script:
1. Check the troubleshooting section above
2. Verify your hardware setup
3. Ensure you have the correct device model

For BK Precision hardware support, contact B&K Precision Corporation directly. 