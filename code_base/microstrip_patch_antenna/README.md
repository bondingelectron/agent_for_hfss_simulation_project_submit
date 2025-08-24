# Microstrip Patch Antenna Simulation

## Overview
This project creates a microstrip patch antenna in ANSYS HFSS using PyAEDT. The simulation includes:
- A probe-fed patch antenna design
- Proper boundary conditions
- Excitation setup
- Solution configuration
- Frequency sweep
- Design validation

## Design Specifications
- **Substrate**: FR4_epoxy (1.6mm thickness)
- **Ground Plane**: Copper (0.035mm thickness)
- **Radiating Patch**: Copper (0.035mm thickness)
- **Patch Dimensions**: 32mm x 40mm (optimized for 2.4GHz)
- **Feed Method**: Probe feed with offset feeding

## Features
1. **Stackup3D Implementation**: Uses the PyAEDT Stackup3D class for accurate layer modeling
2. **Boundary Conditions**: Radiation boundaries applied to air region
3. **Excitation**: Probe port feeding with proper reference to ground plane
4. **Solution Setup**: Adaptive frequency setup at 2.4GHz with 10 maximum passes
5. **Frequency Sweep**: Discrete sweep from 1.5GHz to 3.5GHz in 0.1GHz steps
6. **Validation**: Full design validation without running simulation

## Files
- `patch_antenna.py`: Main simulation script
- `patch_antenna.aedt`: Generated HFSS project file (after running script)
- `patch_simulation.log`: Log file with execution details

## Usage
To run the simulation:
```bash
D:\Anaconda\envs\mcp_env\python.exe patch_antenna.py
```

Note: The script is configured to NOT run the simulation as requested, but only set up all components and validate the design.
