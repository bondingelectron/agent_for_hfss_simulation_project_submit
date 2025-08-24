"""
Classic Microstrip Patch Antenna Simulation Script
This script creates a classic microstrip patch antenna in HFSS using PyAEDT,
simulates S-parameters vs frequency, and performs comprehensive performance analysis.
"""

import os
import logging
import numpy as np
from ansys.aedt.core import Hfss
from ansys.aedt.core.modeler.advanced_cad.stackup_3d import Stackup3D

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('microstrip_patch_simulation.log'),
        logging.StreamHandler()
    ]
)

def calculate_patch_dimensions(target_frequency=2.4, dielectric_constant=4.4, substrate_height=1.6):
    """Calculate patch dimensions using standard formulas"""
    try:
        # Speed of light in mm/s
        c = 3e11  # mm/s
        
        # Calculate patch width (W)
        W = (c / (2 * target_frequency * 1e9)) * np.sqrt(2 / (dielectric_constant + 1))
        
        # Calculate effective dielectric constant
        eff_epsilon = (dielectric_constant + 1) / 2 + (dielectric_constant - 1) / 2 * np.sqrt(1 + 12 * substrate_height / W)
        
        # Calculate patch length (L)
        lambda_eff = c / (target_frequency * 1e9 * np.sqrt(eff_epsilon))
        L = lambda_eff / 2 - 0.824 * substrate_height * (eff_epsilon + 0.3) * (W/substrate_height + 0.264) / (eff_epsilon - 0.258) / (W/substrate_height + 0.8)
        
        return {
            'patch_width': W,
            'patch_length': L,
            'effective_epsilon': eff_epsilon,
            'substrate_height': substrate_height,
            'dielectric_constant': dielectric_constant
        }
        
    except Exception as e:
        logging.error(f"Error calculating patch dimensions: {str(e)}")
        raise

def main():
    """Main function to run the simulation"""
    try:
        logging.info("Starting microstrip patch antenna simulation")
        
        # Initialize HFSS session
        logging.info("Initializing HFSS session...")
        hfss = Hfss(version="2023.1", non_graphical=False, new_desktop=True)
        logging.info("HFSS session initialized successfully")
        
        # Set units
        hfss.modeler.model_units = "mm"
        logging.info("Set model units to millimeters")
        
        # Calculate patch dimensions
        target_frequency = 2.4  # GHz
        dimensions = calculate_patch_dimensions(target_frequency)
        logging.info(f"Calculated patch dimensions: Width={dimensions['patch_width']:.2f}mm, Length={dimensions['patch_length']:.2f}mm")
        
        # Create stackup
        stackup = Stackup3D(hfss)
        
        # Add ground layer
        ground = stackup.add_ground_layer(
            "ground", 
            material="copper", 
            thickness=0.035, 
            fill_material="air"
        )
        
        # Add dielectric layer (FR4 substrate)
        dielectric = stackup.add_dielectric_layer(
            "dielectric", 
            thickness=dimensions['substrate_height'],
            material="FR4_epoxy"
        )
        
        # Add signal layer
        signal = stackup.add_signal_layer(
            "signal", 
            material="copper", 
            thickness=0.035, 
            fill_material="air"
        )
        
        # Create patch antenna
        patch = signal.add_patch(
            patch_length=dimensions['patch_length'],
            patch_width=dimensions['patch_width'],
            patch_name="Microstrip_Patch",
            frequency=target_frequency * 1e9
        )
        
        # Resize the stackup around the patch element
        stackup.resize_around_element(patch)
        
        # Create air region around the antenna
        pad_length = [30, 30, 30, 30, 30, 30]  # Air bounding box buffer in mm
        region = hfss.modeler.create_region(pad_length, is_percentage=False)
        
        # Assign radiation boundary to the air region
        logging.info("Setting up radiation boundaries...")
        hfss.assign_radiation_boundary_to_objects(region)
        
        # Create probe feed port
        logging.info("Creating probe feed port...")
        patch.create_probe_port(ground, rel_x_offset=0.3)
        
        # Set up solution configuration
        logging.info("Setting up solution configuration...")
        setup = hfss.create_setup(name="Microstrip_Patch_Setup")
        setup.solution_frequency = f"{target_frequency}GHz"
        setup.maximum_passes = 15
        setup.minimum_converged_passes = 3
        setup.basis_order = 1
        
        # Create frequency sweep
        sweep_range = 1.0  # GHz range around target frequency
        sweep = setup.create_frequency_sweep(
            name="Frequency_Sweep",
            start_frequency=target_frequency - sweep_range,
            stop_frequency=target_frequency + sweep_range,
            num_of_freq_points=101,
            unit="GHz",
            sweep_type="Interpolating"
        )
        
        # Save project
        project_dir = os.path.join(os.getcwd(), "code_base", "classic_microstrip_patch_antenna")
        if not os.path.exists(project_dir):
            os.makedirs(project_dir)
        
        project_path = os.path.join(project_dir, "classic_microstrip_patch_antenna.aedt")
        hfss.save_project(project_path)
        logging.info(f"Project saved to {project_path}")
        
        # Run simulation
        logging.info("Running simulation...")
        hfss.analyze()
        logging.info("Simulation completed successfully")
        
        # Extract S-parameters
        logging.info("Extracting S-parameters...")
        ports = hfss.excitations
        if not ports:
            raise Exception("No ports found in the design")
        
        port_name = ports[0]
        logging.info(f"Found port: {port_name}")
        
        # Get solution data
        solution_data = hfss.post.get_solution_data(
            expressions=[f"dB(S({port_name},{port_name}))"],
            setup_sweep_name="Microstrip_Patch_Setup : Frequency_Sweep"
        )
        
        if solution_data:
            frequencies = solution_data.primary_sweep_values
            s11_values = solution_data.data_real()
            
            # Handle single value case
            if not isinstance(s11_values, (list, np.ndarray)):
                s11_values = [s11_values]
            elif len(s11_values) == 1:
                s11_values = [s11_values[0]] * len(frequencies)
            
            # Export to CSV
            csv_path = os.path.join(project_dir, "s11_parameters.csv")
            with open(csv_path, 'w') as f:
                f.write("Frequency(GHz),S11(dB)\n")
                for freq, s11 in zip(frequencies, s11_values):
                    f.write(f"{freq},{s11}\n")
            
            logging.info(f"S11 parameters exported to {csv_path}")
            
            # Performance analysis
            min_s11_idx = np.argmin(s11_values)
            resonant_frequency = frequencies[min_s11_idx]
            min_s11 = s11_values[min_s11_idx]
            
            # Calculate bandwidth (S11 < -10 dB)
            s11_threshold = -10
            below_threshold = [s11 < s11_threshold for s11 in s11_values]
            
            if any(below_threshold):
                valid_indices = [i for i, below in enumerate(below_threshold) if below]
                bandwidth_low = frequencies[valid_indices[0]]
                bandwidth_high = frequencies[valid_indices[-1]]
                bandwidth = bandwidth_high - bandwidth_low
                relative_bandwidth = (bandwidth / resonant_frequency) * 100
            else:
                bandwidth_low = bandwidth_high = bandwidth = relative_bandwidth = 0
            
            # Generate performance report
            report_path = os.path.join(project_dir, "performance_report.txt")
            with open(report_path, 'w') as f:
                f.write("=" * 60 + "\n")
                f.write("MICROSTRIP PATCH ANTENNA PERFORMANCE REPORT\n")
                f.write("=" * 60 + "\n\n")
                
                f.write("DESIGN PARAMETERS:\n")
                f.write(f"  Target Frequency: {target_frequency:.2f} GHz\n")
                f.write(f"  Substrate Material: FR4_epoxy\n")
                f.write(f"  Dielectric Constant: {dimensions['dielectric_constant']:.1f}\n")
                f.write(f"  Substrate Height: {dimensions['substrate_height']:.2f} mm\n")
                f.write(f"  Patch Width: {dimensions['patch_width']:.2f} mm\n")
                f.write(f"  Patch Length: {dimensions['patch_length']:.2f} mm\n\n")
                
                f.write("PERFORMANCE METRICS:\n")
                f.write(f"  Resonant Frequency: {resonant_frequency:.3f} GHz\n")
                f.write(f"  Frequency Error: {abs(resonant_frequency - target_frequency)/target_frequency*100:.2f}%\n")
                f.write(f"  Minimum Return Loss (S11): {min_s11:.2f} dB\n")
                f.write(f"  -10 dB Bandwidth: {bandwidth_low:.3f} - {bandwidth_high:.3f} GHz\n")
                f.write(f"  Absolute Bandwidth: {bandwidth:.3f} GHz\n")
                f.write(f"  Relative Bandwidth: {relative_bandwidth:.2f}%\n\n")
                
                f.write("PERFORMANCE ASSESSMENT:\n")
                if min_s11 < -10:
                    f.write("  [GOOD] Good impedance matching (S11 < -10 dB)\n")
                else:
                    f.write("  [WARNING] Needs better impedance matching\n")
                
                if abs(resonant_frequency - target_frequency)/target_frequency*100 < 5:
                    f.write("  [GOOD] Good frequency accuracy (<5% error)\n")
                else:
                    f.write("  [WARNING] Frequency accuracy needs improvement\n")
                
                if relative_bandwidth > 2:
                    f.write("  [GOOD] Reasonable bandwidth achieved\n")
                else:
                    f.write("  [WARNING] Bandwidth could be improved\n")
            
            logging.info(f"Performance report generated: {report_path}")
        
        logging.info("Microstrip patch antenna simulation completed successfully!")
        print("\nSimulation completed successfully!")
        print("Check the following files:")
        print(f"- {os.path.join(project_dir, 'microstrip_patch_simulation.log')}: Detailed execution log")
        print(f"- {csv_path}: S-parameter data")
        print(f"- {report_path}: Comprehensive performance analysis")
        
    except Exception as e:
        logging.error(f"Simulation failed: {str(e)}")
        print(f"Error: {str(e)}")
        raise
        
    finally:
        # Clean up
        if 'hfss' in locals():
            try:
                hfss.release_desktop()
                logging.info("HFSS session released")
            except Exception as e:
                logging.error(f"Error releasing HFSS session: {str(e)}")

if __name__ == "__main__":
    main()
