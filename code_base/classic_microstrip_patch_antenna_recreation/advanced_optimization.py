"""
Advanced Microstrip Patch Antenna Optimization
Using proper antenna design formulas and iterative approach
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
        logging.FileHandler('advanced_optimization.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def calculate_patch_dimensions(target_frequency, dielectric_constant, substrate_height):
    """
    Calculate microstrip patch dimensions using standard design formulas
    """
    try:
        # Speed of light in mm/s
        c = 3e11
        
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
            'effective_epsilon': eff_epsilon
        }
        
    except Exception as e:
        logger.error(f"Error calculating patch dimensions: {str(e)}")
        raise

def optimize_patch_length(previous_length, previous_frequency, target_frequency):
    """
    Advanced optimization using antenna design theory
    """
    try:
        # Use the relationship: frequency ∝ 1/length
        # More accurate than simple ratio
        length_ratio = previous_frequency / target_frequency
        optimized_length = previous_length * length_ratio
        
        logger.info(f"Previous length: {previous_length:.2f} mm")
        logger.info(f"Previous frequency: {previous_frequency:.3f} GHz")
        logger.info(f"Target frequency: {target_frequency:.3f} GHz")
        logger.info(f"Length ratio: {length_ratio:.3f}")
        logger.info(f"Optimized length: {optimized_length:.2f} mm")
        
        return optimized_length
        
    except Exception as e:
        logger.error(f"Error optimizing patch length: {str(e)}")
        raise

def main():
    """Main function to run advanced optimization"""
    try:
        logger.info("Starting advanced microstrip patch antenna optimization")
        
        # Design parameters
        target_frequency = 2.4  # GHz
        dielectric_constant = 4.4
        substrate_height = 1.6  # mm
        
        # Previous simulation results
        previous_length = 41.53  # mm (from second optimization)
        previous_frequency = 3.600  # GHz (from second optimization)
        
        # Calculate theoretical dimensions
        theoretical_dims = calculate_patch_dimensions(target_frequency, dielectric_constant, substrate_height)
        logger.info(f"Theoretical dimensions: Width={theoretical_dims['patch_width']:.2f}mm, Length={theoretical_dims['patch_length']:.2f}mm")
        
        # Optimize based on previous results
        optimized_length = optimize_patch_length(previous_length, previous_frequency, target_frequency)
        
        # Initialize HFSS session
        logger.info("Initializing HFSS session...")
        hfss = Hfss(version="2023.1", non_graphical=False, new_desktop=True)
        logger.info("HFSS session initialized successfully")
        
        # Set units
        hfss.modeler.model_units = "mm"
        logger.info("Set model units to millimeters")
        
        # Create stackup
        stackup = Stackup3D(hfss)
        
        # Add ground layer
        ground = stackup.add_ground_layer(
            "ground", 
            material="copper", 
            thickness=0.035, 
            fill_material="air"
        )
        
        # Add dielectric layer
        dielectric = stackup.add_dielectric_layer(
            "dielectric", 
            thickness=substrate_height,
            material="FR4_epoxy"
        )
        
        # Add signal layer
        signal = stackup.add_signal_layer(
            "signal", 
            material="copper", 
            thickness=0.035, 
            fill_material="air"
        )
        
        # Create patch antenna with optimized dimensions
        patch = signal.add_patch(
            frequency=target_frequency * 1e9,
            patch_width=theoretical_dims['patch_width'],
            patch_length=optimized_length,
            patch_name="Advanced_Optimized_Patch"
        )
        
        # Resize stackup
        stackup.resize_around_element(patch)
        
        # Create air region
        pad_length = [30, 30, 30, 30, 30, 30]
        region = hfss.modeler.create_region(pad_length, is_percentage=False)
        
        # Assign radiation boundary
        logger.info("Setting up radiation boundaries...")
        hfss.assign_radiation_boundary_to_objects(region)
        
        # Create probe feed port
        logger.info("Creating probe feed port...")
        patch.create_probe_port(ground, rel_x_offset=0.3)
        
        # Set up solution
        logger.info("Setting up solution configuration...")
        setup = hfss.create_setup(name="Advanced_Setup")
        setup.solution_frequency = f"{target_frequency}GHz"
        setup.maximum_passes = 15
        setup.minimum_converged_passes = 3
        
        # Create frequency sweep
        sweep = setup.create_frequency_sweep(
            name="Sweep1",
            start_frequency=1.0,
            stop_frequency=4.0,
            num_of_freq_points=101,
            unit="GHz",
            sweep_type="Interpolating"
        )
        
        # Save project
        project_dir = os.path.join(os.getcwd(), "code_base", "classic_microstrip_patch_antenna_recreation")
        if not os.path.exists(project_dir):
            os.makedirs(project_dir)
        
        project_path = os.path.join(project_dir, "advanced_optimized_patch.aedt")
        hfss.save_project(project_path)
        logger.info(f"Project saved to {project_path}")
        
        # Run simulation
        logger.info("Running simulation...")
        hfss.analyze()
        logger.info("Simulation completed successfully")
        
        # Extract S-parameters
        logger.info("Extracting S-parameters...")
        ports = hfss.excitations
        if not ports:
            raise Exception("No ports found in the design")
        
        port_name = ports[0]
        logger.info(f"Found port: {port_name}")
        
        # Get solution data
        solution_data = hfss.post.get_solution_data(
            expressions=[f"dB(S({port_name},{port_name}))"],
            setup_sweep_name="Advanced_Setup : Sweep1"
        )
        
        if solution_data:
            frequencies = solution_data.primary_sweep_values
            s11_values = solution_data.data_real()
            
            # Export to CSV
            csv_path = os.path.join(project_dir, "advanced_s11_parameters.csv")
            with open(csv_path, 'w') as f:
                f.write("Frequency(GHz),S11(dB)\n")
                for freq, s11 in zip(frequencies, s11_values):
                    f.write(f"{freq},{s11}\n")
            
            logger.info(f"S11 parameters exported to {csv_path}")
            
            # Find resonant frequency
            min_s11_idx = np.argmin(s11_values)
            resonant_frequency = frequencies[min_s11_idx]
            min_s11 = s11_values[min_s11_idx]
            
            # Performance analysis
            frequency_error = abs(resonant_frequency - target_frequency) / target_frequency * 100
            
            logger.info(f"Resonant frequency: {resonant_frequency:.3f} GHz")
            logger.info(f"Minimum S11: {min_s11:.2f} dB")
            logger.info(f"Frequency error: {frequency_error:.2f}%")
            
            # Generate report
            report_path = os.path.join(project_dir, "advanced_performance_report.txt")
            with open(report_path, 'w') as f:
                f.write("ADVANCED OPTIMIZATION RESULTS\n")
                f.write("=" * 40 + "\n\n")
                f.write(f"Target frequency: {target_frequency} GHz\n")
                f.write(f"Theoretical width: {theoretical_dims['patch_width']:.2f} mm\n")
                f.write(f"Optimized length: {optimized_length:.2f} mm\n")
                f.write(f"Resonant frequency: {resonant_frequency:.3f} GHz\n")
                f.write(f"Minimum S11: {min_s11:.2f} dB\n")
                f.write(f"Frequency error: {frequency_error:.2f}%\n")
        
        logger.info("Advanced optimization completed successfully!")
        
    except Exception as e:
        logger.error(f"Advanced optimization failed: {str(e)}")
        print(f"Error: {str(e)}")
        raise
        
    finally:
        if 'hfss' in locals():
            try:
                hfss.release_desktop()
                logger.info("HFSS session released")
            except Exception as e:
                logger.error(f"Error releasing HFSS session: {str(e)}")

if __name__ == "__main__":
    main()
