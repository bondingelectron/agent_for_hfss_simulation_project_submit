#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Microstrip Patch Antenna Simulation Script for 2.4 GHz
This script designs and simulates a classic microstrip patch antenna using PyAEDT.
"""

import os
import sys
import math
import logging
import numpy as np
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('microstrip_patch_simulation.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

try:
    import pyaedt
    from pyaedt import Hfss
    logger.info("PyAEDT imported successfully")
except ImportError as e:
    logger.error(f"Failed to import PyAEDT: {e}")
    sys.exit(1)

def calculate_antenna_parameters(f_r=2.4e9, epsilon_r=4.4, h=1.6e-3):
    """
    Calculate microstrip patch antenna dimensions using standard formulas.
    
    Args:
        f_r: Resonant frequency in Hz (default: 2.4 GHz)
        epsilon_r: Substrate dielectric constant (default: 4.4 for FR-4)
        h: Substrate height in meters (default: 1.6 mm)
    
    Returns:
        Dictionary with calculated antenna parameters
    """
    try:
        c = 3e8  # Speed of light in m/s
        
        # Calculate patch width
        W = (c / (2 * f_r)) * math.sqrt(2 / (epsilon_r + 1))
        
        # Calculate effective dielectric constant
        epsilon_reff = ((epsilon_r + 1) / 2) + ((epsilon_r - 1) / 2) * (1 + 12 * (h / W))**(-0.5)
        
        # Calculate effective length
        lambda_g = c / (f_r * math.sqrt(epsilon_reff))
        L_eff = lambda_g / 2
        
        # Calculate fringing length extension
        delta_L = 0.412 * h * ((epsilon_reff + 0.3) * (W/h + 0.264)) / ((epsilon_reff - 0.258) * (W/h + 0.8))
        
        # Calculate actual patch length
        L = L_eff - 2 * delta_L
        
        # Calculate ground plane dimensions (extend by 6h around patch)
        ground_L = L + 12 * h
        ground_W = W + 12 * h
        
        # Calculate feed position (typically L/3 from edge for 50 ohm impedance)
        feed_position = L / 3
        
        params = {
            'f_r': f_r,
            'epsilon_r': epsilon_r,
            'h': h,
            'W': W,
            'epsilon_reff': epsilon_reff,
            'L_eff': L_eff,
            'delta_L': delta_L,
            'L': L,
            'ground_L': ground_L,
            'ground_W': ground_W,
            'feed_position': feed_position
        }
        
        logger.info(f"Calculated antenna parameters:")
        for key, value in params.items():
            if key in ['W', 'L', 'h', 'ground_L', 'ground_W', 'feed_position']:
                logger.info(f"  {key}: {value*1000:.3f} mm")
            else:
                logger.info(f"  {key}: {value}")
        
        return params
        
    except Exception as e:
        logger.error(f"Error calculating antenna parameters: {e}")
        raise

def create_microstrip_patch_antenna():
    """Create and simulate microstrip patch antenna in HFSS."""
    try:
        # Calculate antenna parameters
        params = calculate_antenna_parameters()
        
        # Initialize HFSS
        logger.info("Initializing HFSS...")
        hfss = Hfss(
            projectname="microstrip_patch_antenna_2_4GHz",
            designname="Patch_Antenna",
            solution_type="DrivenModal",
            version="2023.1",
            new_desktop=True,
            close_on_exit=False
        )
        
        # Set units to mm
        hfss.modeler.model_units = "mm"
        logger.info("Set model units to mm")
        
        # Create substrate
        logger.info("Creating substrate...")
        substrate = hfss.modeler.create_box(
            position=[0, 0, 0],
            sizes=[params['ground_W']*1000, params['ground_L']*1000, params['h']*1000],
            name="Substrate",
            material="FR4_epoxy"
        )
        if not substrate:
            raise Exception("Failed to create substrate")
        
        # Create ground plane
        logger.info("Creating ground plane...")
        ground = hfss.modeler.create_box(
            position=[0, 0, -0.1],
            sizes=[params['ground_W']*1000, params['ground_L']*1000, 0.1],
            name="Ground",
            material="pec"
        )
        if not ground:
            raise Exception("Failed to create ground plane")
        
        # Create patch antenna
        logger.info("Creating patch antenna...")
        patch_x = (params['ground_W'] - params['W']) / 2 * 1000
        patch_y = (params['ground_L'] - params['L']) / 2 * 1000
        patch_z = params['h'] * 1000
        
        patch = hfss.modeler.create_rectangle(
            orientation="XY",
            origin=[patch_x, patch_y, patch_z],
            sizes=[params['W']*1000, params['L']*1000],
            name="Patch",
            material="pec"
        )
        if not patch:
            raise Exception("Failed to create patch antenna")
        
        # Create feed line (microstrip line)
        logger.info("Creating feed line...")
        feed_width = 2.0  # mm (typical 50 ohm microstrip line width for FR4)
        feed_length = 10.0  # mm
        feed_x = patch_x + (params['W']*1000 - feed_width) / 2
        feed_y = patch_y - feed_length
        feed_z = patch_z
        
        feed_line = hfss.modeler.create_rectangle(
            orientation="XY",
            origin=[feed_x, feed_y, feed_z],
            sizes=[feed_width, feed_length],
            name="Feed_Line",
            material="pec"
        )
        if not feed_line:
            raise Exception("Failed to create feed line")
        
        # Create wave port
        logger.info("Creating wave port...")
        port_face = hfss.modeler.create_rectangle(
            orientation="XY",
            origin=[feed_x, feed_y - 1, params['h']*1000],
            sizes=[feed_width, 1],
            name="Port_Face"
        )
        if not port_face:
            raise Exception("Failed to create port face")
        
        port = hfss.wave_port(
            assignment=port_face.name,
            integration_line=1,  # Y direction
            name="Port1",
            is_microstrip=True
        )
        if not port:
            raise Exception("Failed to create wave port")
        
        # Create airbox with radiation boundary
        logger.info("Creating airbox...")
        airbox_offset = params['ground_W'] * 1000 / 2  # Airbox extends half the ground width
        airbox = hfss.modeler.create_box(
            position=[-airbox_offset, -airbox_offset, -airbox_offset],
            sizes=[params['ground_W']*1000 + 2*airbox_offset, 
                  params['ground_L']*1000 + 2*airbox_offset, 
                  params['h']*1000 + 2*airbox_offset],
            name="AirBox"
        )
        if not airbox:
            raise Exception("Failed to create airbox")
        
        # Assign radiation boundary to airbox
        radiation_boundary = hfss.assign_radiation_boundary_to_objects(airbox.name)
        if not radiation_boundary:
            raise Exception("Failed to assign radiation boundary")
        
        # Create analysis setup
        logger.info("Creating analysis setup...")
        setup = hfss.create_setup(
            name="Setup1",
            setup_type="HFSSDriven",
            Frequency="2.4GHz",
            MaxPasses=10,
            MaxDeltaS=0.02
        )
        if not setup:
            raise Exception("Failed to create analysis setup")
        
        # Add frequency sweep
        sweep = hfss.create_linear_step_sweep(
            setup="Setup1",
            unit="GHz",
            start_frequency=1,
            stop_frequency=4,
            step_size=0.01,
            name="Sweep1"
        )
        if not sweep:
            raise Exception("Failed to create frequency sweep")
        
        # Run simulation
        logger.info("Starting simulation...")
        success = hfss.analyze()
        if not success:
            raise Exception("Simulation failed")
        logger.info("Simulation completed successfully")
        
        # Extract S-parameters
        logger.info("Extracting S-parameters...")
        report = hfss.post.create_report(
            expressions=["dB(S(Port1,Port1))"],
            context="Sweep1",
            plot_type="Rectangular Plot"
        )
        if not report:
            raise Exception("Failed to create S-parameter report")
        
        # Export results using post processor methods
        logger.info("Exporting results...")
        hfss.post.export_report_to_file(
            output_dir=".",
            plot_name=report.plot_name,
            extension=".csv"
        )
        hfss.post.export_report_to_jpg(
            project_path=".",
            plot_name=report.plot_name,
            image_format="png"
        )
        logger.info("Results exported to CSV and PNG files")
        
        # Analyze performance metrics
        analyze_performance("s11_parameters.csv", params)
        
        # Save project
        hfss.save_project()
        logger.info("Project saved successfully")
        
        return True
        
    except Exception as e:
        logger.error(f"Error in antenna creation: {e}")
        return False
    finally:
        # Release HFSS
        if 'hfss' in locals():
            hfss.release_desktop()

def analyze_performance(csv_file, params):
    """Analyze antenna performance from S-parameter data."""
    try:
        logger.info("Analyzing antenna performance...")
        
        # Load S-parameter data
        data = np.genfromtxt(csv_file, delimiter=',', skip_header=1)
        frequencies = data[:, 0]  # GHz
        s11_db = data[:, 1]       # dB
        
        # Find resonant frequency (minimum S11)
        min_s11_idx = np.argmin(s11_db)
        resonant_freq = frequencies[min_s11_idx]
        min_s11 = s11_db[min_s11_idx]
        
        # Calculate bandwidth (S11 < -10 dB)
        bandwidth_mask = s11_db < -10
        if np.any(bandwidth_mask):
            bw_frequencies = frequencies[bandwidth_mask]
            bw_start = np.min(bw_frequencies)
            bw_end = np.max(bw_frequencies)
            bandwidth = bw_end - bw_start
            fractional_bw = (bandwidth / resonant_freq) * 100
        else:
            bw_start = bw_end = bandwidth = fractional_bw = 0
        
        # Generate performance report
        report_content = f"""
Microstrip Patch Antenna Performance Report
===========================================

Design Parameters:
------------------
Target Frequency: {params['f_r']/1e9:.2f} GHz
Substrate Material: FR-4 (εr = {params['epsilon_r']})
Substrate Height: {params['h']*1000:.2f} mm
Patch Width: {params['W']*1000:.2f} mm
Patch Length: {params['L']*1000:.2f} mm
Ground Plane: {params['ground_W']*1000:.2f} × {params['ground_L']*1000:.2f} mm

Simulation Results:
-------------------
Resonant Frequency: {resonant_freq:.3f} GHz
Minimum Return Loss (S11): {min_s11:.2f} dB
Bandwidth (S11 < -10 dB): {bandwidth:.3f} GHz
Fractional Bandwidth: {fractional_bw:.2f} %
Bandwidth Range: {bw_start:.3f} - {bw_end:.3f} GHz

Performance Assessment:
-----------------------
"""
        if min_s11 < -10:
            report_content += "✓ Antenna is well-matched (S11 < -10 dB)\n"
        else:
            report_content += "✗ Antenna matching needs improvement\n"
        
        if fractional_bw > 5:
            report_content += "✓ Good bandwidth performance\n"
        else:
            report_content += "✗ Limited bandwidth\n"
        
        freq_error = abs(resonant_freq - params['f_r']/1e9) / (params['f_r']/1e9) * 100
        if freq_error < 5:
            report_content += f"✓ Resonant frequency close to target ({freq_error:.1f}% error)\n"
        else:
            report_content += f"✗ Resonant frequency deviation: {freq_error:.1f}%\n"
        
        # Save report
        with open("performance_report.txt", "w") as f:
            f.write(report_content)
        
        logger.info("Performance analysis completed")
        logger.info(report_content)
        
    except Exception as e:
        logger.error(f"Error in performance analysis: {e}")

if __name__ == "__main__":
    logger.info("Starting microstrip patch antenna simulation")
    logger.info(f"Script started at: {datetime.now()}")
    
    try:
        success = create_microstrip_patch_antenna()
        if success:
            logger.info("Microstrip patch antenna simulation completed successfully")
        else:
            logger.error("Microstrip patch antenna simulation failed")
            sys.exit(1)
            
    except KeyboardInterrupt:
        logger.info("Simulation interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)
    
    logger.info(f"Script completed at: {datetime.now()}")
