# Copper Cylinder Creation Project

This project contains a PyAEDT script to create a copper cylinder with specific dimensions and save it as an AEDT project.

## Cylinder Specifications
- **Height**: 2mm
- **Radius**: 10mm  
- **Material**: Copper
- **Orientation**: Z-axis (using Plane.XY)
- **Origin**: [0, 0, 0]

## Files Created
- `cylinder_creation.py` - Main Python script for cylinder creation
- `copper_cylinder_2mm_10mm.aedt` - AEDT project file
- `copper_cylinder_2mm_10mm.aedtresults/` - Results directory

## Script Features
- Uses PyAEDT with HFSS 2023.1
- Proper error handling and logging
- Automatic air region creation around the cylinder
- Resource cleanup with finally block
- Unit conversion from mm to meters (PyAEDT uses meters)

## Usage
```bash
python cylinder_creation.py
```

## Dependencies
- PyAEDT 0.18.1
- ANSYS Electronics Desktop 2023.1

## Logging
The script creates a log file `cylinder_creation.log` with detailed execution information.

## Project Structure
The cylinder is centered at the origin with:
- Radius: 10mm (0.01m)
- Height: 2mm (0.002m)
- Air region padding: 20mm in X/Y, 10mm in Z directions
