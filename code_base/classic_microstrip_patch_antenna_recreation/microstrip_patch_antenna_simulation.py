"""
Classic Microstrip Patch Antenna Recreation and Simulation
This script recreates a classic microstrip patch antenna based on existing examples,
simulates S-parameters vs frequency, and performs comprehensive performance analysis.
Enhanced with better error handling and detailed documentation.
"""

import os
import logging
import numpy as np
from ansys.aedt.core import Hfss
from ansys.aedt.core.modeler.advanced_cad.stackup_3d import Stackup3D

# Configure comprehensive logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('microstrip_patch_simulation_detailed.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def calculate_patch_dimensions(target_frequency=2.4, dielectric_constant=4.4, substrate_height=1.6):
    """
    Calculate microstrip patch dimensions using standard formulas with enhanced error handling.
    
    Args:
        target_frequency (float): Target resonant frequency in GHz
        dielectric_constant (float): Dielectric constant of substrate material
        substrate_height (float): Substrate thickness in mm
        
    Returns:
        dict: Dictionary containing calculated dimensions and parameters
    """
    try:
        # Speed of light in mm/s
        c = 3e11  # mm/s
        
        # Calculate patch width (W) using standard formula
        W = (c / (2 * target_frequency * 1e9)) * np.sqrt(2 / (dielectric_constant + 1))
        
        # Calculate effective dielectric constant
        eff_epsilon = (dielectric_constant + 1) / 2 + (dielectric_constant - 1) / 2 * np.sqrt(1 + 12 * substrate_height / W)
        
        # Calculate patch length (L) with correction factor
        lambda_eff = c / (target_frequency * 1e9 * np.sqrt(eff_epsilon))
        L = lambda_eff / 2 - 0.824 * substrate_height * (eff_epsilon + 0.3) * (W/substrate_height + 0.264) / (eff_epsilon - 0.258) / (W/substrate_height + 0.8)
        
        # Calculate feed width for 50 ohm impedance
        Z0 = 50  # Characteristic impedance
        if W/substrate_height > 1:
            feed_width = substrate_height * (8 * np.exp(Z0 * np.sqrt(eff_epsilon + 1.41) / 87) - 1) / (7 + 4/eff_epsilon)
        else:
            feed_width = substrate_height * (8 * np.exp(Z0 * np.sqrt(eff_epsilon + 1.41) / 87) - 1) / (7 + 4/eff_epsilon) * (eff_epsilon + 1) / (2 * eff_epsilon)
        
        return {
            'patch_width': W,
            'patch_length': L,
            'feed_width': feed_width,
            'effective_epsilon': eff_epsilon,
            'substrate_height': substrate_height,
            'dielectric_constant': dielectric_constant,
            'target_frequency': target_frequency
        }
        
    except Exception as e:
        logger.error(f"Error calculating patch dimensions: {str(e)}")
        raise

def validate_design_parameters(dimensions):
    """
    Validate the calculated design parameters for physical feasibility.
    
    Args:
        dimensions (dict): Dictionary containing antenna dimensions
        
    Returns:
        bool: True if parameters are valid, False otherwise
    """
    try:
        # Check for reasonable values
        if dimensions['patch_width'] <= 0 or dimensions['patch_length'] <= 0:
            logger.error("Patch dimensions must be positive")
            return False
            
        if dimensions['patch_width'] / dimensions['substrate_height'] < 1:
            logger.warning("Patch width is less than substrate height - may not be optimal")
            
        if dimensions['patch_length'] / dimensions['substrate_height'] < 1:
            logger.warning("Patch length is less than substrate height - may not be optimal")
            
        return True
        
    except Exception as e:
        logger.error(f"Error validating design parameters: {str(e)}")
        return False

def main():
    """Main function to run the enhanced microstrip patch antenna simulation"""
    try:
        logger.info("Starting enhanced microstrip patch antenna simulation")
        
        # Initialize HFSS session with enhanced error handling
        logger.info("Initializing HFSS session...")
        try:
            hfss = Hfss(version="2023.1", non_graphical=False, new_desktop=True)
            logger.info("HFSS session initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize HFSS: {str(e)}")
            raise
        
        # Set units
        hfss.modeler.model_units = "mm"
        logger.info("Set model units to millimeters")
        
        # Calculate patch dimensions with enhanced parameters
        target_frequency = 2.4  # GHz
        dimensions = calculate_patch_dimensions(
            target_frequency=target_frequency,
            dielectric_constant=4.4,  # FR4
            substrate_height=1.6      # mm
        )
        
        # Validate design parameters
        if not validate_design_parameters(dimensions):
            raise ValueError("Invalid design parameters calculated")
            
        logger.info(f"Calculated patch dimensions: Width={dimensions['patch_width']:.2f}mm, Length={dimensions['patch_length']:.2f}mm")
        logger.info(f"Effective dielectric constant: {dimensions['effective_epsilon']:.3f}")
        
        # Create stackup using Stackup3D class
        logger.info("Creating 3D stackup...")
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
        
        # Create patch antenna with calculated dimensions (corrected parameter order)
        patch = signal.add_patch(
            frequency=target_frequency * 1e9,
            patch_width=dimensions['patch_width'],
            patch_length=dimensions['patch_length'],
            patch_name="Microstrip_Patch"
        )
        
        # Resize the stackup around the patch element
        stackup.resize_around_element(patch)
        
        # Create air region around the antenna with sufficient buffer
        pad_length = [30, 30, 30, 30, 30, 30]  # Air bounding box buffer in mm
        region = hfss.modeler.create_region(pad_length, is_percentage=False)
        
        # Assign radiation boundary to the air region
        logger.info("Setting up radiation boundaries...")
        hfss.assign_radiation_boundary_to_objects(region)
        
        # Create probe feed port with optimized position (added r parameter)
        logger.info("Creating probe feed port...")
        patch.create_probe_port(ground, rel_x_offset=0.3, r=0.01)
        
        # Set up solution configuration with optimized parameters
        logger.info("Setting up solution configuration...")
        setup = hfss.create_setup(name="Microstrip_Patch_Setup")
        setup.solution_frequency = f"{target_frequency}GHz"
        setup.maximum_passes = 15
        setup.minimum_converged_passes = 3
        setup.basis_order = 1
        setup.percent_error = 1.0  # 1% error tolerance
        
        # Create frequency sweep with wider range for better analysis
        sweep_range = 1.5  # GHz range around target frequency
        sweep = setup.create_frequency_sweep(
            name="Frequency_Sweep",
            start_frequency=max(0.1, target_frequency - sweep_range),  # Ensure positive frequency
            stop_frequency=target_frequency + sweep_range,
            num_of_freq_points=201,  # More points for smoother curves
            unit="GHz",
            sweep_type="Interpolating"
        )
        
        # Save project to dedicated directory
        project_dir = os.path.join(os.getcwd(), "code_base", "classic_microstrip_patch_antenna_recreation")
        if not os.path.exists(project_dir):
            os.makedirs(project_dir)
        
        project_path = os.path.join(project_dir, "classic_microstrip_patch_antenna.aedt")
        hfss.save_project(project_path)
        logger.info(f"Project saved to {project_path}")
        
        # Validate design before simulation
        logger.info("Validating design...")
        validation_result = hfss.validate_full_design()
        if isinstance(validation_result, (list, tuple)) and len(validation_result) == 2:
            errors, passed = validation_result
            if not passed:
                logger.warning(f"Design validation failed with {len(errors)} errors")
                for error in errors:
                    logger.warning(f"  - {error}")
            else:
                logger.info("Design validation passed")
        else:
            logger.info(f"Design validation result: {validation_result}")
        
        # Run simulation
        logger.info("Running simulation...")
        hfss.analyze()
        logger.info("Simulation completed successfully")
        
        # Extract S-parameters with enhanced error handling
        logger.info("Extracting S-parameters...")
        ports = hfss.excitations
        if not ports:
            raise Exception("No ports found in the design")
        
        port_name = ports[0]
        logger.info(f"Found port: {port_name}")
        
        # Get solution data for S11 parameter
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
            
            # Export to CSV with comprehensive data
            csv_path = os.path.join(project_dir, "s11_parameters_detailed.csv")
            with open(csv_path, 'w') as f:
                f.write("Frequency(GHz),S11(dB),VSWR\n")
                for freq, s11 in zip(frequencies, s11_values):
                    # Calculate VSWR from S11
                    if s11 < -100:  # Handle very low values
                        vswr = 1.0
                    else:
                        reflection_coeff = 10**(s11/20)
                        vswr = (1 + abs(reflection_coeff)) / (1 - abs(reflection_coeff))
                    f.write(f"{freq},{s11},{vswr:.3f}\n")
            
            logger.info(f"S11 parameters exported to {csv_path}")
            
            # Comprehensive performance analysis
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
            
            # Calculate VSWR at resonant frequency
            reflection_coeff_res = 10**(min_s11/20)
            vswr_res = (1 + abs(reflection_coeff_res)) / (1 - abs(reflection_coeff_res))
            
            # Generate comprehensive performance report
            report_path = os.path.join(project_dir, "comprehensive_performance_report.txt")
            with open(report_path, 'w') as f:
                f.write("=" * 70 + "\n")
                f.write("COMPREHENSIVE MICROSTRIP PATCH ANTENNA PERFORMANCE REPORT\n")
                f.write("=" * 70 + "\n\n")
                
                f.write("DESIGN PARAMETERS:\n")
                f.write(f"  Target Frequency: {target_frequency:.2f} GHz\n")
                f.write(f"  Substrate Material: FR4_epoxy\n")
                f.write(f"  Dielectric Constant: {dimensions['dielectric_constant']:.1f}\n")
                f.write(f"  Substrate Height: {dimensions['substrate_height']:.2f} mm\n")
                f.write(f"  Patch Width: {dimensions['patch_width']:.2f} mm\n")
                f.write(f"  Patch Length: {dimensions['patch_length']:.2f} mm\n")
                f.write(f"  Effective Dielectric Constant: {dimensions['effective_epsilon']:.3f}\n\n")
                
                f.write("PERFORMANCE METRICS:\n")
                f.write(f"  Resonant Frequency: {resonant_frequency:.3f} GHz\n")
                f.write(f"  Frequency Error: {abs(resonant_frequency - target_frequency)/target_frequency*100:.2f}%\n")
                f.write(f"  Minimum Return Loss (S11): {min_s11:.2f} dB\n")
                f.write(f"  VSWR at Resonance: {vswr_res:.2f}\n")
                f.write(f"  -10 dB Bandwidth: {bandwidth_low:.3f} - {bandwidth_high:.3f} GHz\n")
                f.write(f"  Absolute Bandwidth: {bandwidth:.3f} GHz\n")
                f.write(f"  Relative Bandwidth: {relative_bandwidth:.2f}%\n\n")
                
                f.write("PERFORMANCE ASSESSMENT:\n")
                if min_s11 < -10:
                    f.write("  [EXCELLENT] Excellent impedance matching (S11 < -10 dB)\n")
                elif min_s11 < -6:
                    f.write("  [GOOD] Good impedance matching (S11 < -6 dB)\n")
                else:
                    f.write("  [POOR] Poor impedance matching needs improvement\n")
                
                if vswr_res < 2.0:
                    f.write("  [EXCELLENT] Excellent VSWR (< 2.0)\n")
                elif vswr_res < 3.0:
                    f.write("  [GOOD] Good VSWR (< 3.0)\n")
                else:
                    f.write("  [POOR] Poor VSWR needs improvement\n")
                
                if abs(resonant_frequency - target_frequency)/target_frequency*100 < 2:
                    f.write("  [EXCELLENT] Excellent frequency accuracy (<2% error)\n")
                elif abs(resonant_frequency - target_frequency)/target_frequency*100 < 5:
                    f.write("  [GOOD] Good frequency accuracy (<5% error)\n")
                else:
                    f.write("  [POOR] Frequency accuracy needs improvement\n")
                
                if relative_bandwidth > 3:
                    f.write("  [GOOD] Good bandwidth achieved\n")
                elif relative_bandwidth > 1:
                    f.write("  [FAIR] Moderate bandwidth\n")
                else:
                    f.write("  [POOR] Bandwidth could be improved\n")
            
            logger.info(f"Comprehensive performance report generated: {report_path}")
            
            # Generate plot data for visualization
            plot_path = os.path.join(project_dir, "s11_plot_data.txt")
            with open(plot_path, 'w') as f:
                f.write("# Frequency(GHz) S11(dB)\n")
                for freq, s11 in zip(frequencies, s11_values):
                    f.write(f"{freq} {s11}\n")
            
            logger.info(f"Plot data exported to {plot_path}")
        
        logger.info("Microstrip patch antenna simulation and analysis completed successfully!")
        print("\n" + "="*60)
        print("SIMULATION COMPLETED SUCCESSFULLY!")
        print("="*60)
        print("Generated files:")
        print(f"- {os.path.join(project_dir, 'microstrip_patch_simulation_detailed.log')}: Detailed execution log")
        print(f"- {csv_path}: S-parameter data with VSWR")
        print(f"- {report_path}: Comprehensive performance analysis")
        print(f"- {plot_path}: Plot data for visualization")
        print(f"- {project_path}: HFSS project file")
        print("="*60)
        
    except Exception as e:
        logger.error(f"Simulation failed: {str(e)}")
        print(f"Error: {str(e)}")
        raise
        
    finally:
        # Clean up
        if 'hfss' in locals():
            try:
                hfss.release_desktop()
                logger.info("HFSS session released")
            except Exception as e:
                logger.error(f"Error releasing HFSS session: {str(e)}")

if __name__ == "__main__":
    main()
